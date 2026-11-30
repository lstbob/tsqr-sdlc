# bishop infrastructure issues — tsqr test suites (2026-11-29 to 2026-11-30)

The goal of the run period was to add integration and e2e test suites to all tsqr services with bishop and to merge them with git flow. The entries below stopped runs for reasons outside the product code. Product defects that the tests found (for example tsqr-gateway#27) are not in this log.

| # | Issue | Category | Status | General |
| --- | --- | --- | --- | --- |
| 1 | tsqr-common had no solution file | repo configuration | fixed | yes |
| 2 | Vulnerable Microsoft.OpenApi in TSQR.Common.WebApi 1.4.0 | dependency | fixed | no |
| 3 | Three agent calls ended without output at 17:42 | bishop defect | no repeat | yes (bishop itself) |
| 4 | Shared .NET CI ran the e2e scenarios without a stack | CI pipeline | fixed | no |
| 5 | The e2e admin had no community | e2e environment | fixed | no |
| 6 | Integration tests in CI did not find the infra scripts | CI pipeline | fixed | no |
| 7 | Autheo login rate limit in the e2e suites | e2e environment | partly open | no |
| 8 | The e2e CI job could not clone the private repos | secrets and permissions | fixed | yes |
| 9 | A caller workflow used the shared CI from develop | CI pipeline | fixed | no |
| 10 | Run folders used stale sibling repos | bishop defect | fixed | yes (bishop itself) |
| 11 | bishop clean kept the run branch | bishop defect | fixed | yes (bishop itself) |
| 12 | bishop resume kept old gate results | bishop defect | fixed | yes (bishop itself) |
| 13 | Merge conflicts between runs on the same repo | work planning | open (planning rule) | yes |
| 14 | A release PR stayed open after its merge | CI pipeline | fixed | no |

## 1. tsqr-common had no solution file

- **Category:** repo configuration
- **Effect:** lstbob/tsqr-common#23 stopped with "the tests fail on the unchanged code" (lstbob/bishop#17). The release issue tsqr-common#24 could not start, and ten service issues waited for it.
- **Cause:** the .NET gates find the solution with `ls *.sln *.slnx`. tsqr-common had only `.csproj` files, so `dotnet test ""` stopped with `MSB1003: Specify a project or solution file`. The tests never ran, and the bishop message was misleading.
- **Fix:** tsqr-common#25 → PR #26 added `TSQR.Common.slnx`. tsqr-common#30 → PR #31 removed the duplicate `TSQR.Common.sln`. bishop#18 → bishop 0.4.2: the gate stops with `bishop: no .sln or .slnx file at the repo root or one level down`.
- **Status:** fixed.
- **General:** yes.

## 2. Vulnerable Microsoft.OpenApi in TSQR.Common.WebApi 1.4.0

- **Category:** dependency
- **Effect:** the deps gate failed in the service runs. The runs added the upgrade themselves and then stopped.
- **Cause:** `TSQR.Common.WebApi` 1.4.0 brings `Microsoft.OpenApi` 2.0.0, which has a high-severity advisory (GHSA-v5pm-xwqc-g5wc).
- **Fix:** tsqr-common#23 → PR #27, `TSQR.Common.WebApi` 1.4.1. Upgrades: tsqr-autheo#32 → #33, tsqr-tool-lib#85 → #86, tsqr-support#26 → #27, tsqr-soup-kitchen#38 → #39, tsqr-learning#7 → #8, tsqr-gateway#19 → #20.
- **Status:** fixed.
- **General:** no.

## 3. Three agent calls ended without output at 17:42

- **Category:** bishop defect
- **Effect:** tsqr-autheo#30, tsqr-common#23 and tsqr-communities#36 failed with `AgentError` at 17:42 on 2026-11-29 (lstbob/bishop#13, #14, #15).
- **Cause:** not verified. Each call returned 0 tokens and a cost of $0 in the same minute. The probable cause is the 5-hour usage limit, which bishop did not detect as a limit.
- **Fix:** the runs were started again. bishop 0.5.0 (bishop#35) reads the usage from the `rate_limit_event` of each agent call and pauses at 70%.
- **Status:** no repeat after 0.5.0.
- **General:** yes (bishop itself).

## 4. Shared .NET CI ran the e2e scenarios without a stack

- **Category:** CI pipeline
- **Effect:** CI of tsqr-communities PR #39 failed.
- **Cause:** the test step of `tsqr-deploy/.github/workflows/dotnet-ci.yml` ran all tests, also the scenarios with `Category=e2e`, and no stack was running.
- **Fix:** tsqr-deploy#52 → PR #53: the test step uses `--filter "Category!=e2e"`. tsqr-deploy v0.1.0.
- **Status:** fixed.
- **General:** no.

## 5. The e2e admin had no community

- **Category:** e2e environment
- **Effect:** the e2e gate of tsqr-learning#3 failed with 403 (lstbob/bishop#61).
- **Cause:** in a fresh e2e stack, the seeded admin was not a member of a community, so the community APIs answered 403.
- **Fix:** tsqr-deploy#56 → PR #57: the e2e-only seed `e2e/seed/90-e2e-admin-member.sql` links the admin to member 1. tsqr-deploy v0.1.1.
- **Status:** fixed.
- **General:** no.

## 6. Integration tests in CI did not find the infra scripts

- **Category:** CI pipeline
- **Effect:** CI of tsqr-soup-kitchen PR #43 failed.
- **Cause:** the Testcontainers tests read the database init scripts from tsqr-deploy, but the CI job did not check out tsqr-deploy.
- **Fix:** tsqr-deploy#63 → PR #64: the shared CI checks out tsqr-deploy and sets `TSQR_DEPLOY_INFRA_DIR`. tsqr-deploy v0.1.3. A local run also needs `TSQR_DEPLOY_INFRA_DIR=~/dev/tsqr/tsqr-deploy/infra`.
- **Status:** fixed.
- **General:** no.

## 7. Autheo login rate limit in the e2e suites

- **Category:** e2e environment
- **Effect:** e2e gates failed with 429 in tsqr-support#25 (lstbob/bishop#83), tsqr-identity#25 (lstbob/bishop#88) and tsqr-ui#16 (lstbob/bishop#90).
- **Cause:** Autheo allows 5 logins per minute for each client IP. The suites signed in as the admin in every scenario.
- **Fix:** tsqr-deploy#67 → PR #68: the e2e template signs in once per run. tsqr-deploy v0.1.4. Run branch commits: tsqr-support `66b1f78`, tsqr-identity `5d2167c`, tsqr-ui `105e419` (the Playwright suite keeps the admin cookies).
- **Status:** fixed for these suites. On 2026-11-30 the CI e2e job found the same 429 in tsqr-communities (fixed in tsqr-communities PR #43). Open: the suites of tsqr-gateway, tsqr-soup-kitchen, tsqr-learning and tsqr-autheo still sign in once per scenario; they pass today.
- **General:** no.

## 8. The e2e CI job could not clone the private repos

- **Category:** secrets and permissions
- **Effect:** the e2e job of tsqr-tool-lib PR #87 (tsqr-tool-lib#83) and tsqr-support PR #31 (tsqr-support#25) failed with `ci-prepare: cannot clone lstbob/tsqr-autheo`.
- **Cause:** the e2e job builds the stack from the other tsqr repos, which are private. The default `GITHUB_TOKEN` can read only the calling repo.
- **Fix:** tsqr-deploy#71 (content in commit `4fa4ff3`), tsqr-deploy v0.1.5: the optional secret `TSQR_REPOS_TOKEN`, a fine-grained token with Contents: Read-only on the `lstbob/tsqr-*` repos. The caller workflow passes it with `secrets: inherit`. The secret was set on the service repos on 2026-11-30.
- **Status:** fixed.
- **General:** yes.

## 9. A caller workflow used the shared CI from develop

- **Category:** CI pipeline
- **Effect:** the run for tsqr-support#25 wrote `uses: lstbob/tsqr-deploy/.github/workflows/dotnet-ci.yml@develop` and no `secrets: inherit`.
- **Cause:** the agent copied a wrong reference. All tsqr repos call the shared workflows with `@main`.
- **Fix:** corrected in tsqr-support PR #31.
- **Status:** fixed.
- **General:** no.

## 10. Run folders used stale sibling repos

- **Category:** bishop defect
- **Effect:** the e2e-up gate of tsqr-identity#25 failed (lstbob/bishop#71). The e2e stack built old code of the other services.
- **Cause:** the copies of the sibling repos in a run folder were not updated when `develop` moved.
- **Fix:** bishop#72 → bishop 0.5.7: the gates refresh the sibling copies before each gate pass.
- **Status:** fixed.
- **General:** yes (bishop itself).

## 11. bishop clean kept the run branch

- **Category:** bishop defect
- **Effect:** a fresh run after `bishop clean` reused old commits.
- **Cause:** `bishop clean` did not delete the local run branch in the mirrors.
- **Fix:** bishop#67 → bishop 0.5.6.
- **Status:** fixed.
- **General:** yes (bishop itself).

## 12. bishop resume kept old gate results

- **Category:** bishop defect
- **Effect:** a resumed run did not run the gates again.
- **Cause:** `bishop resume` kept `gates` in `state.json`.
- **Fix:** bishop#78 → bishop 0.5.8: resume clears the gate results.
- **Status:** fixed.
- **General:** yes (bishop itself).

## 13. Merge conflicts between runs on the same repo

- **Category:** work planning
- **Effect:** merges failed for tsqr-autheo PR #37 (lstbob/bishop#55) and tsqr-deploy PR #60 (lstbob/bishop#66). tsqr-tool-lib PR #87 and tsqr-support PR #31 also had conflicts.
- **Cause:** two issues in the same repo changed the same files, for example the solution file. The second PR conflicted when the first one merged into `develop`. tsqr-support#24 also added a small e2e project that tsqr-support#25 created too.
- **Fix:** the conflicts were resolved by hand, and the PRs were merged.
- **Status:** open as a planning rule: queue issues that change the same files one at a time.
- **General:** yes.

## 14. A release PR stayed open after its merge

- **Category:** CI pipeline
- **Effect:** tsqr-deploy PR #72 stayed open after its content was in `develop`.
- **Cause:** not verified (GitHub did not detect the merge).
- **Fix:** closed by hand. The content is in commit `4fa4ff3` and in tsqr-deploy v0.1.5.
- **Status:** fixed.
- **General:** no.

## Sources

- bishop alert issues in https://github.com/lstbob/bishop/issues (#13–#15, #17, #55, #61, #66, #71, #83, #88, #90).
- Issues and pull requests of the `lstbob/tsqr-*` repositories, read with `gh` on 2026-11-30.
- The bishop watcher log (`journalctl --user -u bishop-watch`) and the run folders in `~/.bishop/runs/`.
- The run report `~/dev/runs/2026-11-29-bishop-tsqr-run.md`.
- Entries 3 and 14 give a cause that is not verified. All other causes were verified against these records.
