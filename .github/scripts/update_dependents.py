#!/usr/bin/env python3
import argparse
import difflib
import json
import os
import re
import subprocess
import sys
import tempfile
import time

EXTENSIONS = (".csproj", ".props", ".targets")
ELEMENT = re.compile(r"<(PackageReference|PackageVersion)\b[^>]*>")
INCLUDE = re.compile(r'\bInclude="([^"]*)"')
VERSION = re.compile(r'(\bVersion=")([^"]*)(")')
AUTHOR_NAME = "lstbob"
AUTHOR_EMAIL = "215401515+lstbob@users.noreply.github.com"
LABEL = "dependencies"
LABEL_COLOR = "0366d6"
CHECK_WAIT_SECONDS = 600
POLL_SECONDS = 30


def parse_packages(text):
    items = []
    for item in text.split():
        package_id, _, version = item.partition("@")
        if not package_id or not version:
            raise ValueError(f"Invalid package item: {item}")
        items.append((package_id, version))
    return items


def version_tuple(version):
    core = re.split(r"[-+]", version.strip(), maxsplit=1)[0]
    parts = core.split(".")
    if not 1 <= len(parts) <= 3 or not all(p.isdigit() for p in parts):
        return None
    numbers = [int(p) for p in parts]
    while len(numbers) < 3:
        numbers.append(0)
    return tuple(numbers)


def is_lower(current, target):
    current_tuple = version_tuple(current)
    target_tuple = version_tuple(target)
    if current_tuple is None or target_tuple is None:
        return False
    return current_tuple < target_tuple


def make_slug(items):
    joined = "-".join(f"{package_id}@{version}" for package_id, version in items)
    return joined.lower().replace(".", "-").replace("@", "-")


def issue_title(items):
    return "Update " + ", ".join(f"{package_id} to {version}" for package_id, version in items)


def replace_versions(text, items):
    targets = {package_id.lower(): version for package_id, version in items}
    changes = []

    def replace_element(match):
        element = match.group(0)
        include = INCLUDE.search(element)
        if not include:
            return element
        target = targets.get(include.group(1).lower())
        if target is None:
            return element
        version = VERSION.search(element)
        if not version or not is_lower(version.group(2), target):
            return element
        changes.append((include.group(1), version.group(2), target))
        return element[: version.start(2)] + target + element[version.end(2):]

    return ELEMENT.sub(replace_element, text), changes


def run(args, cwd=None, env=None, check=True):
    result = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True)
    if check and result.returncode != 0:
        raise RuntimeError(f"{' '.join(args[:4])} failed: {result.stderr.strip()}")
    return result


def gh_json(args):
    return json.loads(run(["gh"] + args).stdout)


def branch_exists(owner, repo, branch):
    return run(["gh", "api", f"repos/{owner}/{repo}/branches/{branch}"], check=False).returncode == 0


def find_base(owner, repo, default_branch):
    return "develop" if branch_exists(owner, repo, "develop") else default_branch


def remote_files(owner, repo, base):
    tree = gh_json(["api", f"repos/{owner}/{repo}/git/trees/{base}?recursive=1"])
    for entry in tree.get("tree", []):
        if entry.get("type") == "blob" and entry["path"].endswith(EXTENSIONS):
            content = run([
                "gh", "api", f"repos/{owner}/{repo}/contents/{entry['path']}?ref={base}",
                "-H", "Accept: application/vnd.github.raw",
            ]).stdout
            yield entry["path"], content


def command_find(args):
    items = parse_packages(args.packages)
    repos = gh_json(["repo", "list", args.owner, "--limit", "1000",
                     "--json", "name,isArchived,defaultBranchRef"])
    targets = []
    for repo in sorted(repos, key=lambda r: r["name"]):
        name = repo["name"]
        if not name.startswith(args.prefix) or repo["isArchived"] or name == args.exclude:
            continue
        default_branch = (repo.get("defaultBranchRef") or {}).get("name")
        if not default_branch:
            continue
        base = find_base(args.owner, name, default_branch)
        for _, content in remote_files(args.owner, name, base):
            if replace_versions(content, items)[1]:
                targets.append({"repo": name, "base": base})
                break
    print(json.dumps(targets))


def open_pr_exists(owner, repo, slug):
    prs = gh_json(["pr", "list", "--repo", f"{owner}/{repo}", "--state", "open",
                   "--limit", "200", "--json", "headRefName"])
    suffix = f"-update-shared-libraries-{slug}"
    return any(pr["headRefName"].endswith(suffix) for pr in prs)


def ensure_label(owner, repo):
    labels = gh_json(["label", "list", "--repo", f"{owner}/{repo}", "--limit", "200",
                      "--json", "name"])
    if LABEL not in [label["name"] for label in labels]:
        run(["gh", "label", "create", LABEL, "--repo", f"{owner}/{repo}", "--color", LABEL_COLOR])


def local_changes(workdir, items):
    changed = []
    for root, dirs, files in os.walk(workdir):
        dirs[:] = [d for d in dirs if d != ".git"]
        for file_name in files:
            if not file_name.endswith(EXTENSIONS):
                continue
            path = os.path.join(root, file_name)
            with open(path, encoding="utf-8-sig", newline="") as handle:
                original = handle.read()
            updated, changes = replace_versions(original, items)
            if changes:
                changed.append((path, original, updated))
    return changed


def write_preserving_bom(path, text):
    with open(path, "rb") as handle:
        bom = handle.read(3) == b"\xef\xbb\xbf"
    with open(path, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as handle:
        handle.write(text)


def wait_for_checks(repo_ref, pr):
    deadline = time.time() + CHECK_WAIT_SECONDS
    while True:
        result = run(["gh", "pr", "checks", str(pr), "--repo", repo_ref, "--json", "name"],
                     check=False)
        try:
            if json.loads(result.stdout):
                return True
        except json.JSONDecodeError:
            pass
        if time.time() >= deadline:
            return False
        time.sleep(POLL_SECONDS)


def command_update(args):
    items = parse_packages(args.packages)
    repo_ref = f"{args.owner}/{args.repo}"
    slug = make_slug(items)
    title = issue_title(items)

    if open_pr_exists(args.owner, args.repo, slug):
        print(f"{repo_ref}: an open update PR exists for {slug}. Skip.")
        return 0

    with tempfile.TemporaryDirectory() as tmp:
        workdir = os.path.join(tmp, args.repo)
        run(["gh", "repo", "clone", repo_ref, workdir, "--", "--branch", args.base])
        changed = local_changes(workdir, items)
        if not changed:
            print(f"{repo_ref}: nothing to update.")
            return 0

        if args.dry_run:
            print(f"Issue title: {title}")
            print(f"Branch: feature/<issue>-update-shared-libraries-{slug}")
            for path, original, updated in changed:
                relative = os.path.relpath(path, workdir)
                sys.stdout.writelines(difflib.unified_diff(
                    original.splitlines(keepends=True), updated.splitlines(keepends=True),
                    f"a/{relative}", f"b/{relative}"))
            return 0

        ensure_label(args.owner, args.repo)
        issue_url = run(["gh", "issue", "create", "--repo", repo_ref, "--title", title,
                         "--label", LABEL,
                         "--body", "Automatic update after a shared library release."]).stdout.strip()
        issue = int(issue_url.rstrip("/").rsplit("/", 1)[1])
        branch = f"feature/{issue}-update-shared-libraries-{slug}"

        run(["git", "checkout", "-b", branch], cwd=workdir)
        for path, _, updated in changed:
            write_preserving_bom(path, updated)
        env = dict(os.environ,
                   GIT_AUTHOR_NAME=AUTHOR_NAME, GIT_AUTHOR_EMAIL=AUTHOR_EMAIL,
                   GIT_COMMITTER_NAME=AUTHOR_NAME, GIT_COMMITTER_EMAIL=AUTHOR_EMAIL)
        run(["git", "add", "-A"], cwd=workdir)
        run(["git", "commit", "-m", f"{title}\n\nCloses #{issue}"], cwd=workdir, env=env)
        run(["git", "push", "-u", "origin", branch], cwd=workdir)

        body = ("Automatic update after a shared library release.\n\n"
                f"Closes #{issue}.\n\n"
                "The PR merges by itself when its checks pass.")
        pr_url = run(["gh", "pr", "create", "--repo", repo_ref, "--base", args.base,
                      "--head", branch, "--title", title, "--body", body]).stdout.strip()
        pr = int(pr_url.rstrip("/").rsplit("/", 1)[1])
        print(f"{repo_ref}: opened PR #{pr}")

        if not wait_for_checks(repo_ref, pr):
            run(["gh", "pr", "comment", str(pr), "--repo", repo_ref, "--body",
                 "No checks started. A person must merge this PR."])
            print(f"{repo_ref}: no checks started for PR #{pr}", file=sys.stderr)
            return 1

        watch = run(["gh", "pr", "checks", str(pr), "--repo", repo_ref, "--watch",
                     "--interval", str(POLL_SECONDS)], check=False)
        if watch.returncode != 0:
            run(["gh", "pr", "comment", str(pr), "--repo", repo_ref, "--body",
                 "The checks failed. A person must fix this PR."])
            print(f"{repo_ref}: checks failed for PR #{pr}", file=sys.stderr)
            return 1

        run(["gh", "pr", "merge", str(pr), "--repo", repo_ref, "--merge"])
        run(["gh", "issue", "close", str(issue), "--repo", repo_ref,
             "--comment", f"Merged with #{pr}."])
        print(f"{repo_ref}: merged PR #{pr}")
        return 0


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)

    find = sub.add_parser("find")
    find.add_argument("--owner", required=True)
    find.add_argument("--prefix", default="tsqr-")
    find.add_argument("--exclude", required=True)
    find.add_argument("--packages", required=True)

    update = sub.add_parser("update")
    update.add_argument("--owner", required=True)
    update.add_argument("--repo", required=True)
    update.add_argument("--base", required=True)
    update.add_argument("--packages", required=True)
    update.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()
    if args.command == "find":
        command_find(args)
        return 0
    return command_update(args)


if __name__ == "__main__":
    sys.exit(main())
