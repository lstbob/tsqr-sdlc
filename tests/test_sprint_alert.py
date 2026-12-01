import datetime as dt
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "sprint-alert"
WORKFLOW = ROOT / ".github" / "workflows" / "sprint-alert.yml"

SPRINT = "Sprint 12"
PROJECT_TOKEN = "project-token"
ISSUE_TOKEN = "issue-token"

FAKE_GH = """#!{python}
import json, os, sys

args = sys.argv[1:]
with open(os.environ["FAKE_GH_LOG"], "a") as log:
    log.write(json.dumps({{"args": args, "token": os.environ.get("GH_TOKEN")}}) + "\\n")

if args[:2] == ["label", "list"]:
    print("[]")
elif args[:2] == ["label", "create"]:
    pass
elif args[:2] == ["issue", "list"]:
    stored = json.load(open(os.environ["FAKE_GH_ISSUES"]))
    fields = args[args.index("--json") + 1].split(",")
    print(json.dumps([{{k: v for k, v in i.items() if k in fields}} for i in stored]))
elif args[:2] == ["issue", "create"]:
    print("https://github.com/lstbob/tsqr-sdlc/issues/99")
elif args[:2] == ["api", "graphql"]:
    print(open(os.environ["FAKE_GH_STATE"]).read())
"""


def graphql_payload(days_to_end, open_items=3):
    duration = 14
    start = dt.date.today() + dt.timedelta(days=days_to_end - (duration - 1))
    nodes = []
    for n in range(1, open_items + 1):
        nodes.append(
            {
                "id": f"item-{n}",
                "content": {
                    "number": n,
                    "title": f"Task {n}",
                    "state": "OPEN",
                    "url": f"https://github.com/lstbob/tsqr-tool-lib/issues/{n}",
                    "repository": {"nameWithOwner": "lstbob/tsqr-tool-lib"},
                    "subIssues": {"totalCount": 0},
                },
                "fieldValues": {
                    "nodes": [
                        {"field": {"name": "Estimate(SP)"}, "number": 3},
                        {"field": {"name": "Status"}, "name": "In progress"},
                        {"field": {"name": "Priority"}, "name": "P1"},
                        {
                            "field": {"name": "bob-sprint"},
                            "iterationId": "it-12",
                            "title": SPRINT,
                        },
                    ]
                },
            }
        )
    iteration = {
        "id": "it-12",
        "title": SPRINT,
        "startDate": start.isoformat(),
        "duration": duration,
    }
    return {
        "data": {
            "user": {
                "projectV2": {
                    "id": "proj-1",
                    "title": "TSQR",
                    "field": {
                        "id": "field-1",
                        "name": "bob-sprint",
                        "configuration": {
                            "iterations": [iteration],
                            "completedIterations": [],
                        },
                    },
                    "items": {
                        "pageInfo": {"hasNextPage": False, "endCursor": None},
                        "nodes": nodes,
                    },
                }
            }
        }
    }


class SprintAlertTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        bindir = self.tmp / "bin"
        bindir.mkdir()
        gh = bindir / "gh"
        gh.write_text(FAKE_GH.format(python=sys.executable))
        gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
        self.bindir = bindir
        self.log = self.tmp / "gh.log"
        self.log.write_text("")
        self.issues_file = self.tmp / "issues.json"
        self.issues_file.write_text("[]")
        self.state_file = self.tmp / "state.json"
        self.set_sprint(days_to_end=1)

    def set_sprint(self, days_to_end, open_items=3):
        self.state_file.write_text(json.dumps(graphql_payload(days_to_end, open_items)))

    def set_stored_alerts(self, alerts):
        self.issues_file.write_text(json.dumps(alerts))

    def run_script(self, *args, gh_token=PROJECT_TOKEN, issue_token=ISSUE_TOKEN):
        env = {
            k: v
            for k, v in os.environ.items()
            if not k.startswith(("SPRINT_", "GH_", "ISSUE_GH_", "GITHUB_"))
        }
        env["PATH"] = f"{self.bindir}{os.pathsep}{env.get('PATH', '')}"
        env["FAKE_GH_LOG"] = str(self.log)
        env["FAKE_GH_ISSUES"] = str(self.issues_file)
        env["FAKE_GH_STATE"] = str(self.state_file)
        if gh_token is not None:
            env["GH_TOKEN"] = gh_token
        if issue_token is not None:
            env["ISSUE_GH_TOKEN"] = issue_token
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            env=env,
            cwd=self.tmp,
        )

    def calls(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    def calls_of(self, *prefix):
        return [c for c in self.calls() if c["args"][: len(prefix)] == list(prefix)]

    def issue_calls(self):
        return [c for c in self.calls() if c["args"][0] in ("label", "issue")]

    def render_alert(self):
        proc = self.run_script("--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        first, _, body = proc.stdout.partition("\n")
        match = re.fullmatch(r"--- (.*) ---", first)
        self.assertIsNotNone(match, proc.stdout)
        self.log.write_text("")
        return match.group(1), body.rstrip("\n")


class IssueTokenTests(SprintAlertTestCase):
    def test_create_uses_issue_token_for_label_and_issue_calls(self):
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(self.calls_of("label", "list"))
        self.assertTrue(self.calls_of("label", "create"))
        self.assertTrue(self.calls_of("issue", "list"))
        self.assertTrue(self.calls_of("issue", "create"))
        for call in self.issue_calls():
            self.assertEqual(call["token"], ISSUE_TOKEN, call["args"])

    def test_project_graphql_call_uses_gh_token(self):
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        graphql = self.calls_of("api", "graphql")
        self.assertTrue(graphql)
        for call in graphql:
            self.assertEqual(call["token"], PROJECT_TOKEN)

    def test_issue_calls_fall_back_to_gh_token_when_issue_token_unset(self):
        proc = self.run_script(issue_token=None)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(self.calls_of("issue", "create"))
        for call in self.issue_calls():
            self.assertEqual(call["token"], PROJECT_TOKEN, call["args"])


class UpdateTests(SprintAlertTestCase):
    def stored_alert(self, title, body):
        return {
            "number": 7,
            "title": title,
            "body": body,
            "url": "https://github.com/lstbob/tsqr-sdlc/issues/7",
        }

    def assert_edit_then_comment(self, new_title):
        edits = self.calls_of("issue", "edit")
        comments = self.calls_of("issue", "comment")
        self.assertEqual(len(edits), 1)
        self.assertEqual(len(comments), 1)
        self.assertEqual(edits[0]["token"], ISSUE_TOKEN)
        self.assertEqual(comments[0]["token"], ISSUE_TOKEN)
        self.assertEqual(comments[0]["args"][2], "7")
        args = comments[0]["args"]
        self.assertEqual(args[args.index("--body") + 1], new_title)
        calls = self.calls()
        self.assertLess(calls.index(edits[0]), calls.index(comments[0]))
        self.assertFalse(self.calls_of("issue", "create"))

    def test_update_with_changed_title_edits_then_comments_with_issue_token(self):
        self.set_sprint(days_to_end=0)
        new_title, new_body = self.render_alert()
        old_title = new_title.replace("ends today", "ends tomorrow")
        self.assertNotEqual(old_title, new_title)
        self.set_stored_alerts([self.stored_alert(old_title, new_body)])
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assert_edit_then_comment(new_title)

    def test_update_with_changed_body_edits_then_comments(self):
        new_title, new_body = self.render_alert()
        self.set_stored_alerts([self.stored_alert(new_title, new_body + "\n- stale line")])
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assert_edit_then_comment(new_title)

    def test_unchanged_alert_makes_no_write_call(self):
        title, body = self.render_alert()
        self.set_stored_alerts([self.stored_alert(title, body)])
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(self.calls_of("issue", "list"))
        self.assertFalse(self.calls_of("issue", "edit"))
        self.assertFalse(self.calls_of("issue", "comment"))
        self.assertFalse(self.calls_of("issue", "create"))

    def test_unchanged_alert_with_trailing_whitespace_makes_no_write_call(self):
        title, body = self.render_alert()
        self.set_stored_alerts([self.stored_alert(title, body + "\r\n")])
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(self.calls_of("issue", "edit"))
        self.assertFalse(self.calls_of("issue", "comment"))


class DryRunTests(SprintAlertTestCase):
    def test_dry_run_prints_alert_and_makes_no_issue_call(self):
        proc = self.run_script("--dry-run", issue_token=None)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(f"{SPRINT} ends tomorrow — 3 open items", proc.stdout)
        self.assertIn(f"**{SPRINT} ends tomorrow.**", proc.stdout)
        self.assertEqual(self.issue_calls(), [])


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.text = WORKFLOW.read_text()

    def run_step(self):
        match = re.search(
            r"^( *)- name: Create or update sprint-end alert\n(.*?)(?=^\1- |\Z)",
            self.text,
            re.S | re.M,
        )
        self.assertIsNotNone(match, "run step not found")
        return match.group(0)

    def test_workflow_cron_is_off_peak_minute(self):
        crons = re.findall(r"^\s*-\s*cron:\s*\"([^\"]+)\"", self.text, re.M)
        self.assertEqual(crons, ["17 5 * * *"])

    def test_workflow_passes_github_token_as_issue_gh_token(self):
        step = self.run_step()
        self.assertRegex(step, r"(?m)^\s*ISSUE_GH_TOKEN:\s*\$\{\{\s*github\.token\s*\}\}\s*$")
        self.assertRegex(step, r"(?m)^\s*GH_TOKEN:\s*\$\{\{\s*secrets\.PROJECT_TOKEN\s*\}\}\s*$")
        self.assertIn("python3 scripts/sprint-alert", step)
        for line in step.splitlines():
            if "ISSUE_GH_TOKEN" in line:
                self.assertNotIn("PROJECT_TOKEN", line)


class CloseTests(SprintAlertTestCase):
    def store_alert(self, title):
        self.set_stored_alerts(
            [
                {
                    "number": 7,
                    "title": title,
                    "body": "b",
                    "url": "https://github.com/lstbob/tsqr-sdlc/issues/7",
                }
            ]
        )

    def test_alert_is_closed_when_the_sprint_has_no_open_items(self):
        self.set_sprint(days_to_end=0, open_items=0)
        self.store_alert(f"⏰ {SPRINT} ends today — 1 open item")
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        closes = self.calls_of("issue", "close")
        self.assertEqual(len(closes), 1)
        args = closes[0]["args"]
        self.assertIn("7", args)
        self.assertIn(f"{SPRINT} has no open items", args[args.index("--comment") + 1])
        self.assertEqual(closes[0]["token"], ISSUE_TOKEN)
        self.assertFalse(self.calls_of("issue", "create"))
        self.assertFalse(self.calls_of("issue", "edit"))
        self.assertFalse(self.calls_of("issue", "comment"))

    def test_alert_is_closed_when_the_sprint_ended_long_ago(self):
        self.set_sprint(days_to_end=-5, open_items=0)
        self.store_alert(f"⏰ {SPRINT} ends today — 1 open item")
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(len(self.calls_of("issue", "close")), 1)

    def test_alert_stays_open_when_the_sprint_has_open_items(self):
        self.set_sprint(days_to_end=-5, open_items=2)
        self.store_alert(f"⏰ {SPRINT} ends today — 1 open item")
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(self.calls_of("issue", "close"))

    def test_alert_of_an_unknown_sprint_stays_open(self):
        self.set_sprint(days_to_end=0, open_items=0)
        self.store_alert("⏰ Sprint 99 ends today — 1 open item")
        proc = self.run_script()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(self.calls_of("issue", "close"))

    def test_dry_run_closes_nothing(self):
        self.set_sprint(days_to_end=0, open_items=0)
        self.store_alert(f"⏰ {SPRINT} ends today — 1 open item")
        proc = self.run_script("--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.issue_calls(), [])


if __name__ == "__main__":
    unittest.main()
