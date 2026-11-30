# Testing and release strategy

This folder describes which tests run where in the tsqr repos, and why. It covers the work of people and of the bishop agent factory (https://github.com/lstbob/bishop). Status date: 2026-11-30.

The main rule: one gate for every author. Continuous integration (CI) on the pull request (PR) decides the merge. The checks that bishop runs before it opens a PR give the agent fast feedback. They do not replace CI.

## Where each test level runs

| Level | When | What runs | Decides |
|---|---|---|---|
| Agent loop (bishop) | Before bishop opens a PR | Format, build, unit, integration, and end-to-end (e2e) tests (own suite, fresh stack) in the run folder | Feedback for the agent. Not the merge. |
| Pull request into `develop` | Every PR, from any author | `ci / build-test`: build, unit and integration tests (`Category!=e2e`). `ci / e2e`: the own e2e suite of the repo against a fresh stack | The merge into `develop`. |
| Release PR into `main` | Each release (`release/<version>`) | The same CI on the release PR. Later: all service e2e suites together (planned) | The merge into `main` and the tag. |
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

**What:** All service e2e suites run together only before a production deploy, from the release branches. The suite in tsqr-e2e holds no test cases of its own. Status: planned in lstbob/tsqr-e2e#14.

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
| Playwright e2e tests: tsqr-support-ui | lstbob/tsqr-support-ui#6 | open |
| Release waits for checks, `review_paths` | lstbob/bishop#101 | done |
| All suites together from the release branches | lstbob/tsqr-e2e#14 | planned |
| Smoke test after deploy | — | planned (no deploy pipeline yet) |

## Findings from the CI rollout (2026-11-30)

- The first CI e2e run of tsqr-communities found a product defect: the gateway route for `POST /api/communities/quick-register` had no `Authenticated` policy, so the gateway did not exchange the token and Communities answered 401 (lstbob/tsqr-gateway#35). bishop's local runs did not find it. This supports D1.
- The same run found the Autheo login limit (429) in the communities suite. The suite now signs in once per run.
- One release back-merge failed because `develop` changed at the same time. The release itself was correct. The back-merge was merged after its checks passed.

## Files

- [research.md](research.md): the industry practice behind these decisions, with sources.
- [agentic-development.md](agentic-development.md): the rules for the bishop agent factory.
- [release-gate.md](release-gate.md): the release flow and its checks.
