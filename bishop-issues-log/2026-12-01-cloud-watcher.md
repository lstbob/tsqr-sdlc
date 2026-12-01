# bishop infrastructure issues — cloud watcher (2026-12-01)

The goal of the run period was to run bishop in GitHub Actions, so a label on an issue starts the work with the local computer off. The entries below stopped or delayed runs for reasons outside the product code.

| # | Issue | Category | Status | General |
| --- | --- | --- | --- | --- |
| 1 | GitHub started no scheduled run of the cloud workflow | CI pipeline | fixed | yes |
| 2 | The cloud watcher paused at a usage that the local watcher did not measure | secrets and permissions | open | yes |
| 3 | The steps of a cloud run were not visible | bishop defect | fixed | yes (bishop itself) |

## 1. GitHub started no scheduled run of the cloud workflow

- **Category:** CI pipeline
- **Effect:** a labeled issue stayed untouched until a person started the workflow `bishop-cloud` by hand. All runs before 21:00 UTC had the event `workflow_dispatch`.
- **Cause:** not verified. The workflow had a schedule every 10 minutes and then every 5 minutes. GitHub started 0 runs from the schedule in more than 3 hours.
- **Fix:** lstbob/bishop#161 → PR #162 → bishop 0.7.11. The workflow runs `bishop watch --interval 120 --for 240`, and its last step starts the next run. The schedule runs one time each hour as a backup.
- **Status:** fixed. The first restart of the chain by its own last step was not observed on 2026-12-01.
- **General:** yes. Do not use a GitHub schedule as the only trigger of a watcher.

## 2. The cloud watcher paused at a usage that the local watcher did not measure

- **Category:** secrets and permissions
- **Effect:** the cloud watcher paused at 74% and then 79% of the 7-day Claude usage limit (lstbob/bishop#142). It started no agent until the label `bishop:approve` was added.
- **Cause:** not verified. One hour later the local watcher measured 1% for the 7-day limit, with a different reset time. The two watchers possibly read different usage pools.
- **Fix:** none. The approval lets the cloud watcher continue until the window resets.
- **Status:** open. Next step: compare the account of the secret `CLAUDE_CODE_OAUTH_TOKEN` with the account of the local login.
- **General:** yes. A cloud watcher measures the usage with its own token.

## 3. The steps of a cloud run were not visible

- **Category:** bishop defect
- **Effect:** no run stopped. A person could not see the step of a cloud run: bishop-monitor read only the local work folder, and GitHub gives the log of a workflow run only after the run ends.
- **Cause:** the run state of the cloud watcher exists only on the GitHub runner.
- **Fix:** bishop 0.7.12 (lstbob/bishop PR #165): bishop-monitor has a Cloud section. bishop 0.7.13 (PR #169): with `publish_state = true`, bishop writes the run state in one status comment on the issue, and bishop-monitor shows the stage graph of a cloud run.
- **Status:** fixed. The first run with a status comment was lstbob/tsqr-support#19 at 22:04 UTC on 2026-12-01; bishop-monitor showed its steps.
- **General:** yes (bishop itself).

## Results of the run period

The cloud watcher completed three issues with the local computer not involved: lstbob/tsqr-sdlc#34 (PR #39, release 0.1.7), lstbob/tsqr-common#13 (PR #44, release 1.4.6) and lstbob/tsqr-identity#18 (PR #41, release 0.1.4). The PRs of the last two changed files in `review_paths`, so a person merged them, and bishop released them after the merge. tsqr-identity#18 was labeled from the GitHub phone app and was taken 1 minute and 41 seconds later.

## Sources

- Workflow runs of `bishop-cloud` in https://github.com/lstbob/bishop/actions (runs 46728543999, 46740866342, 46744112676, 46752969731), read with `gh` on 2026-12-01.
- bishop alert issues lstbob/bishop#142, #160 and #168, and the issues and pull requests named in the entries, read with `gh` on 2026-12-01.
- The usage file `~/.bishop/usage.json` of the local watcher, read on 2026-12-01.
- Entries 1 and 2 give a cause that is not verified. All other statements were verified against these records.
