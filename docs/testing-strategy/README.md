# Testing and release strategy

This folder describes which tests run where in the tsqr repos, and why. It covers the work of people and of the bishop agent factory (https://github.com/lstbob/bishop). Status date: 2026-11-30.

The main rule: one gate for every author. Continuous integration (CI) on the pull request (PR) decides the merge. The checks that bishop runs before it opens a PR give the agent fast feedback. They do not replace CI.

## Where each test level runs

| Level | When | What runs | Decides |
|---|---|---|---|
| Agent loop (bishop) | Before bishop opens a PR | Format, build, unit, integration, and end-to-end (e2e) tests (own suite, fresh stack) in the run folder | Feedback for the agent. Not the merge. |
| Pull request into `develop` | Every PR, from any author | `ci / build-test`: build, unit and integration tests (`Category!=e2e`). `ci / e2e`: the own e2e suite of the repo against a fresh stack | The merge into `develop`. |
| Release PR into `main` | Each release (`release/<version>`) | The same CI on the release PR. Before a production deploy: all service e2e suites together (`release-e2e` in tsqr-e2e) | The merge into `main` and the tag. |
| Deploy | After each production deploy | A short smoke test (planned; no automatic production deploy exists yet) | If the deploy stays. |

## Decisions

### D1 CI runs the tests on every pull request, also after bishop ran them

**What:** CI runs the tests on every pull request, also after bishop ran them.

**Why:**
- The same gate applies to every author: bishop, a person, or another tool.
- CI tests the merge of the branch with the target branch. The target branch can move while bishop works.
- A report from an agent that the tests pass is not evidence. CI is a separate system.
- A check in CI can block a merge. A local run cannot.

### D2 bishop keeps its local checks

**What:** bishop keeps its local checks.

**Why:**
- They give the agent fast feedback in its loop.
- They keep red pull requests rare.

### D3 Each service and each UI owns its e2e suite

**What:** Each service and each UI owns its e2e suite, and its pipeline runs only that suite. .NET services use Reqnroll. UI apps use Playwright in TypeScript.

**Why:**
- A team can change and release a service without the suites of other services.
- The rule comes from the workspace CLAUDE.md.

### D4 All service e2e suites run together only before a production deploy

**What:** All service e2e suites run together only before a production deploy, from the release branches. The suite in tsqr-e2e holds no test cases of its own. Status: done in lstbob/tsqr-e2e#14 (workflow `release-e2e`).

**Why:**
- The combined run is slow and needs all services.
- Per-service suites catch most defects earlier.

### D5 The merge rule is enforced by bishop and the scripts, not by GitHub

**What:** The merge rule is enforced by bishop and the scripts, not by GitHub. bishop merges a PR only after its checks pass. Its release step waits for the checks of the release PR (lstbob/bishop#101). A person can still merge a red PR by hand. Do not do that. If the repos move to GitHub Pro, add `ci / build-test` and `ci / e2e` as required status checks on `develop` and `main`.

**Why:**
- The tsqr repos are private on a free GitHub plan. Branch protection and rulesets return "Upgrade to GitHub Pro or make this repository public to enable this feature."

### D6 A person merges risky changes

**What:** A person merges risky changes. The bishop project key `review_paths` lists the files. If a PR changes one of them, bishop does not merge it and labels it `bishop:ready` (lstbob/bishop#101). The tsqr list:
- `.github/**` (CI workflows)
- `**/Directory.Packages.props`, `**/package.json`, `**/package-lock.json`, `**/nuget.config` (dependencies)
- `**/Security/**`, `**/Auth/**`, `**/Authentication/**`, `**/Authorization/**` (security code)
- `infra/**`
- `e2e/seed/**`
- `**/appsettings*.json` (configuration)

**Why:**
- Guidance for AI agents advises no self-merge for medium- and high-risk changes.

### D7 bishop never merges its self-improvement pull requests

**What:** bishop never merges its self-improvement pull requests (label `bishop:improve`). A person reviews and merges them.

**Why:**
- These PRs change the harness or the shared infrastructure.
- A wrong change affects every later run.

### D8 Test users are created for each run

**What:** The e2e stack creates the admin for each run with a random password. `tsqr-deploy/e2e/stack-up.sh` seeds the user and masks the password in GitHub Actions. It passes `TSQR_ADMIN_EMAIL` and `TSQR_ADMIN_PASSWORD` to the tests as `BISHOP_ENV` lines. The e2e template requires `TSQR_ADMIN_PASSWORD` and has no default password (lstbob/tsqr-deploy#84). The Autheo integration tests seed their own test admin (lstbob/tsqr-autheo#45).

**Why:**
- No password is stored, known, or rotated. Each stack exists for one run only.
- CI, bishop, and the release suite use the same mechanism.
- Stored test credentials are only needed for tests against a shared environment, for example a later staging system. GitHub keeps such values in Environments (per repo) or in organization secrets and variables. These are the GitHub counterpart of Azure variable groups. A personal account has no organization secrets, so each repo then needs its own copy.

### D9 The base database scripts seed no known password

**What:** `infra/03-autheo.sql` no longer seeds `admin@townssquare.local` with the documented password `ChangeMe!123`. `infra/40-autheo-admin.sh` seeds the admin only when `TSQR_ADMIN_PASSWORD_HASH` is set in `.env`. `scripts/hash-password.py` makes the hash. A check in `e2e/checks/` fails when an infra script holds a password or a password hash (lstbob/tsqr-deploy#83).

**Why:**
- Every database made from the base scripts, production included, got an admin with a known password.
- The check keeps a password from coming back into the scripts.

## Status

| Item | Issue | State |
|---|---|---|
| E2E job in CI: tsqr-support, tsqr-tool-lib | — | done |
| E2E job in CI: tsqr-autheo | lstbob/tsqr-autheo#40 | done |
| E2E job in CI: tsqr-communities | lstbob/tsqr-communities#42 | done |
| E2E job in CI: tsqr-gateway | lstbob/tsqr-gateway#31 | done |
| Shared CI and e2e job: tsqr-identity | lstbob/tsqr-identity#32 | done |
| E2E job in CI: tsqr-learning | lstbob/tsqr-learning#12 | done |
| E2E job in CI: tsqr-soup-kitchen | lstbob/tsqr-soup-kitchen#46 | done |
| E2E job in CI: tsqr-ui | lstbob/tsqr-ui#20 | done |
| Shared Node CI runs the `test:e2e` script (playwright-bdd) | lstbob/tsqr-deploy#75 | done |
| Playwright e2e tests: tsqr-support-ui | lstbob/tsqr-support-ui#6 | done |
| Release waits for checks, `review_paths` | lstbob/bishop#101 | done |
| All suites together from the release branches | lstbob/tsqr-e2e#14 | done |
| Sign-in in the support web app | lstbob/tsqr-support-ui#7 | done |
| Support web app calls the API through the gateway | lstbob/tsqr-support-ui#8 | done |
| E2E stack starts the support web app | lstbob/tsqr-deploy#79 | done |
| Test admin per run (D8) | lstbob/tsqr-deploy#84 | done |
| No known admin password in the base scripts (D9) | lstbob/tsqr-deploy#83 | done |
| Gateway suite signs in once per run | lstbob/tsqr-gateway#39 | done |
| Smoke test after deploy | — | planned (no deploy pipeline yet) |

## Findings from the CI rollout (2026-11-30)

- The first CI e2e run of tsqr-communities found a product defect: the gateway route for `POST /api/communities/quick-register` had no `Authenticated` policy, so the gateway did not exchange the token and Communities answered 401 (lstbob/tsqr-gateway#35). bishop's local runs did not find it. This supports D1.
- The same run found the Autheo login limit (429) in the communities suite. The suite now signs in once per run.
- One release back-merge failed because `develop` changed at the same time. The release itself was correct. The back-merge was merged after its checks passed.
- The first release suite run failed: the workflow cloned with a `PACKAGES_TOKEN` secret that did not exist. The second run failed in 7 of 10 .NET suites: restoring `TSQR.Common` from GitHub Packages returned 401. The runner now clones with `TSQR_REPOS_TOKEN` and packs `TSQR.Common` into a local NuGet feed, as the shared CI does (lstbob/tsqr-e2e#14).
- The third run passed: 10 suites on one stack, 104 .NET scenarios and 14 Playwright scenarios. The runner waits 61 seconds between suites, because Autheo allows 5 logins per minute for each client IP.
- The support web app called `tsqr-support` directly through nginx, past the gateway. The fix sends the API calls through the gateway (lstbob/tsqr-support-ui#8).
- The support web app suite has 27 scenarios. The ticket scenarios sign in first, because ticket submission needs a signed-in user (decision on lstbob/tsqr-support-ui#7). The app keeps the token in memory, so the suite signs in for real once per run and reuses the answer.
- The full release suite passed with all 11 suites on one stack: 104 .NET scenarios, 14 tsqr-ui scenarios, 27 tsqr-support-ui scenarios, and the tsqr-deploy checks.
- The manual release script merged one release PR before CI registered its checks. It now waits up to 180 seconds for the checks to appear and then for them to pass, as bishop does. No release PR of 2026-11-30 had a failed check.

## Files

- [research.md](research.md): the industry practice behind these decisions, with sources.
- [agentic-development.md](agentic-development.md): the rules for the bishop agent factory.
- [release-gate.md](release-gate.md): the release flow and its checks.
