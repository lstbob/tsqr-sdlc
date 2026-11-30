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
| 7 | Autheo login rate limit in the e2e suites | e2e environment | fixed | no |
| 8 | The e2e CI job could not clone the private repos | secrets and permissions | fixed | yes |
| 9 | A caller workflow used the shared CI from develop | CI pipeline | fixed | no |
| 10 | Run folders used stale sibling repos | bishop defect | fixed | yes (bishop itself) |
| 11 | bishop clean kept the run branch | bishop defect | fixed | yes (bishop itself) |
| 12 | bishop resume kept old gate results | bishop defect | fixed | yes (bishop itself) |
| 13 | Merge conflicts between runs on the same repo | work planning | fixed | yes |
| 14 | A release PR stayed open after its merge | CI pipeline | fixed | no |
| 15 | The release suite could not clone or restore packages | secrets and permissions | fixed | no |
| 16 | The support web app bypassed the gateway | repo configuration | fixed | no |
| 17 | The tamper guard reverted test fixes without a message | bishop defect | fixed | yes (bishop itself) |
| 18 | A release back-merge failed because develop moved | CI pipeline | fixed | yes |
| 19 | A build output file of 143 MB was staged | work planning | fixed | yes |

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
- **Status:** fixed. On 2026-11-30 the CI e2e job found the same 429 in tsqr-communities (fixed in tsqr-communities PR #43). The gateway suite now signs in once per run (lstbob/tsqr-gateway#39, v0.1.6). The autheo suite needs no cache: its logins come from its own sign-in scenarios (lstbob/tsqr-autheo#44, closed). The release suite waits 61 seconds between suites.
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
- **Fix:** the conflicts were resolved by hand, and the PRs were merged. bishop 0.7.0 (lstbob/bishop#114) adds the `sync` node: when the base branch moves, bishop merges it into the PR branch, a fix agent resolves conflicts, and CI runs again. bishop also runs the issues of one repo one at a time.
- **Status:** fixed in bishop 0.7.0.
- **General:** yes.

## 14. A release PR stayed open after its merge

- **Category:** CI pipeline
- **Effect:** tsqr-deploy PR #72 stayed open after its content was in `develop`.
- **Cause:** not verified (GitHub did not detect the merge).
- **Fix:** closed by hand. The content is in commit `4fa4ff3` and in tsqr-deploy v0.1.5.
- **Status:** fixed.
- **General:** no.

## 15. The release suite could not clone or restore packages

- **Category:** secrets and permissions
- **Effect:** the only release-e2e run of 2026-11-29 failed at the clone. On 2026-11-30 a run failed in 7 of 10 .NET suites.
- **Cause:** the workflow used a `PACKAGES_TOKEN` secret that did not exist. The suites restored `TSQR.Common` from GitHub Packages without a token (401).
- **Fix:** lstbob/tsqr-e2e#14 (PR #15): the workflow clones with `TSQR_REPOS_TOKEN`. It packs `TSQR.Common` and `TSQR.Common.WebApi` into a local NuGet feed.
- **Status:** fixed.
- **General:** no.

## 16. The support web app bypassed the gateway

- **Category:** repo configuration
- **Effect:** the app could not start in the e2e stack, so lstbob/tsqr-support-ui#6 could not run its tests.
- **Cause:** `nginx.conf` proxied `/api/` to `http://tsqr-support:8080`. The e2e stack resets the container names, and the app skipped the token exchange of the gateway.
- **Fix:** lstbob/tsqr-support-ui#8 (PR #9, v0.1.1) sends `/api/` to `http://gateway:8080`. lstbob/tsqr-deploy#79 (PR #80, v0.1.7) starts the app in the e2e stack and prints `TSQR_SUPPORT_UI_URL`.
- **Status:** fixed.
- **General:** no.

## 17. The tamper guard reverted test fixes without a message

- **Category:** bishop defect
- **Effect:** lstbob/tsqr-support#25 stopped after 3 review rounds. Each round reported fixes that were not in the branch.
- **Cause:** the tamper guard restores locked test files. The review fixes to test files were reverted, and the agent was not told.
- **Fix:** bishop 0.7.0 (lstbob/bishop#114): review findings on test files go to the tests agent. Reverts are reported to the agent and on the PR. Untracking a generated file that `.gitignore` ignores is allowed.
- **Status:** fixed.
- **General:** yes (bishop itself).

## 18. A release back-merge failed because develop moved

- **Category:** CI pipeline
- **Effect:** the back-merge PR of a tsqr-learning release failed with "Base branch was modified".
- **Cause:** another merge into `develop` happened at the same time.
- **Fix:** bishop 0.7.0 retries the back-merge (`merge_with_retry`). The manual release script waits for the checks.
- **Status:** fixed.
- **General:** yes.

## 19. A build output file of 143 MB was staged

- **Category:** work planning
- **Effect:** GitHub rejected a push to lstbob/tsqr-e2e.
- **Cause:** `git add -A` staged old local build output (`src/TSQR.E2E/bin/...`). bishop also commits with `git add -A`.
- **Fix:** the commit was redone with only the intended files. bishop 0.7.0 treats a staged file above `max_file_mb` (5 MB) as a static check finding.
- **Status:** fixed.
- **General:** yes.

## Sources

- bishop alert issues in https://github.com/lstbob/bishop/issues (#13–#15, #17, #55, #61, #66, #71, #83, #88, #90).
- Issues and pull requests of the `lstbob/tsqr-*` repositories, read with `gh` on 2026-11-30.
- GitHub Actions runs of lstbob/tsqr-e2e (release-e2e) and the PRs named in entries 15 to 19, read with `gh` on 2026-11-30.
- The bishop watcher log (`journalctl --user -u bishop-watch`) and the run folders in `~/.bishop/runs/`.
- The run report `~/dev/runs/2026-11-29-bishop-tsqr-run.md`.
- Entries 3 and 14 give a cause that is not verified. All other causes were verified against these records.
