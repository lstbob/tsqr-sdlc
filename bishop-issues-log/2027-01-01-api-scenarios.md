# bishop infrastructure issues — @api scenarios in a library (2027-01-01)

The run period took the next Sprint 16 items of the audit v3.5 work. The entry below stopped a run for a reason outside the product code.

| # | Issue | Category | Status | General |
| --- | --- | --- | --- | --- |
| 1 | The spec step wrote `@api` scenarios for a repo with no e2e suite | bishop defect | open | yes |

## 1. The spec step wrote `@api` scenarios for a repo with no e2e suite

- **Category:** bishop defect
- **Effect:** lstbob/tsqr-common#17 stopped two times at the node `tests_first` with the stage `needs_human` ($1.05 and $1.07). The draft PR is lstbob/tsqr-common#99.
- **Cause:** the acceptance line of the issue said "With Postgres stopped, `/api/health` returns 200 and `/api/health/ready` returns 503". The spec step made two `@api` scenarios from it. tsqr-common is a shared library and has no e2e suite or Reqnroll project, so the tests step could not write step definitions. In-process HTTP tests already covered the same behaviour. The earlier tsqr-common specs (for example specs/12, specs/13 and specs/58) use only `@unit`.
- **Fix:** a change of the tags to `@unit` on the PR branch (commit f5ed0cf) did not help. `bishop:retry` continues from the spec that bishop saved in the run, not from the branch. The acceptance section of lstbob/tsqr-common#17 now asks for in-process tests and `@unit` scenarios only. A clean run of `bishop-cloud` with the input `clean` set to `lstbob/tsqr-common#17` writes a new spec.
- **Status:** open. Next step: make sure that the clean run passes the node `tests_first`. Then make the spec step use only the test levels that the repo can run.
- **General:** yes. A repo without an e2e suite must not get `@api` scenarios. Write the acceptance of an issue in a library repo as in-process behaviour.

## Results of the run period

The cloud watcher completed three issues that were split from lstbob/tsqr-common#16: lstbob/tsqr-sdlc#67 (PR #68, release 0.1.14), lstbob/tsqr-tool-lib#211 (PR #212, release 0.1.28) and lstbob/tsqr-support#86 (PR #87, release 0.1.12). lstbob/tsqr-common#16 stopped at the node `spec` because PR #58 already did its code; a person closed it and split the rest.
