# bishop issues log

This folder records the infrastructure and configuration issues that stopped bishop runs on the tsqr repos. bishop is the factory that runs the tsqr issues with Claude agents (https://github.com/lstbob/bishop). An entry is a cause outside the product code: tokens, permissions, pipeline configuration, the e2e test environment, dependencies, or a defect in bishop itself. A normal gate failure because of wrong product code is not an entry.

## Files

One file for each bishop run period, named `YYYY-MM-DD-<topic>.md`.

- [2026-11-29-tsqr-test-suites.md](2026-11-29-tsqr-test-suites.md): the integration and e2e test suites for all services, 2026-11-29 to 2026-11-30.
- [2026-12-01-cloud-watcher.md](2026-12-01-cloud-watcher.md): the first runs of the cloud watcher in GitHub Actions, 2026-12-01.
- [2027-01-01-api-scenarios.md](2027-01-01-api-scenarios.md): `@api` scenarios that a library repo cannot run, 2027-01-01.

## Entry format

Each entry has these fields, as a bullet list:

- **Category**: one of: repo configuration, CI pipeline, secrets and permissions, e2e environment, dependency, bishop defect, work planning.
- **Effect**: what stopped, with the bishop alert issue if one exists.
- **Cause**: the reason.
- **Fix**: issues, PRs and releases.
- **Status**: fixed, or open with the next step.
- **General**: yes if the issue applies to any project that uses bishop. Then the bishop README describes the requirement.

## Add an entry

1. When a bishop run stops, read the alert issue in lstbob/bishop. For a local run, read the run folder `~/.bishop/runs/<owner>__<repo>__<number>`. For a cloud run, read the status comment on the issue and the log of the `bishop-cloud` workflow run in lstbob/bishop.
2. If the cause is outside the product code, add an entry to the file of the current run period.
3. If the issue applies to any project, also update the requirements section of the bishop README.
