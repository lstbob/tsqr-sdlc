# Release gate

## Flow

1. A work branch (`feature/<issue>-<slug>` or `bugfix/<issue>-<slug>`) starts from `develop`.
2. Its PR into `develop` runs `ci / build-test` and `ci / e2e`. The PR merges only when both pass.
3. After the merge, bishop or the release script creates `release/<version>` from `develop`. Use SemVer for one service. Use CalVer `YYYY.MM.MICRO` for a release across many services.
4. The release PR into `main` runs the same CI again. The release merges only when the checks pass. If they fail, the release PR stays open.
5. bishop tags `v<version>` on `main` and merges `main` back into `develop`.
6. Before a production deploy, all service e2e suites run together on one stack (`release-e2e` in lstbob/tsqr-e2e). The workflow runs on each push to a CalVer platform release branch (`release/20YY.*`) of tsqr-e2e. Start it by hand with an empty `release` input to test the `main` branch of every repo. A deploy pipeline can call it with `workflow_call`. It needs the secret `TSQR_REPOS_TOKEN`.
7. After a deploy, a short smoke test runs (planned; no deploy pipeline exists yet).

## Why the release runs CI again

- The release branch can contain more than one change.
- The merge into `main` makes the production images (`push-image` on the default branch).
- GitLab calls the end-to-end suite the last line of defense before the default branch (see research.md).

## Enforcement

GitHub branch protection is not available for these private repos on the free plan. bishop and the release scripts wait for green checks before they merge (D5). A person must not merge a red release PR by hand.

## Test users

Each e2e stack creates its admin with a random password for that run (D8 in README.md). No test password is stored in a secret or a variable.

## Sources

See [research.md](research.md). The flow is our own decision, based on the git flow rule in the workspace CLAUDE.md.
