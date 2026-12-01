# Rules for the bishop agent factory

bishop takes a GitHub issue with the label `bishop` to a reviewed, merged, and released PR. These rules keep its work under the same gates as the work of a person.

## The loop

1. bishop writes the specification and the tests first. A red check proves that the new tests fail before the change, when the issue changes behaviour.
2. bishop runs its own checks (format, build, unit, integration, e2e) in its run folder until they pass. The run folder is on the GitHub runner for the cloud watcher and on the developer computer for the local watcher.
3. Review agents (code and security) read the change.
4. bishop opens the PR, and CI runs. bishop fixes CI failures (at most 2 rounds).
5. bishop merges only when CI passes and the PR changes no file in `review_paths`.
6. bishop releases `develop` into `main` and waits for the checks of the release PR.

## Rules

- A failing test means the product code is wrong. Fix the code. Never weaken, skip, or delete a test to make broken code pass.
- The checks of bishop are feedback for the agent. CI on the PR decides the merge (D1, D2).
- A person merges PRs that change files in `review_paths` (D6) and all `bishop:improve` PRs (D7).
- bishop pauses at 70% of the Claude usage limit and waits for an approval or the reset.
- A diff above `max_diff_lines` (1500 lines) stops the run.
- bishop labels its PRs and issues (`bishop:*`), so reviewers know the author.
- The cloud watcher runs all labeled issues. Only an issue with the label `bishop:local` runs on the local watcher.
- Infrastructure issues that stop runs go into [bishop-issues-log](../../bishop-issues-log/README.md).

## Practice compared with bishop

| Practice | bishop |
|---|---|
| CI is the merge gate, not the agent's report | Yes, when the e2e job runs in every repo (see the status in README.md) |
| Required status checks without a bypass | Not possible on the free plan; bishop enforces it (D5) |
| The agent writes only to its own branches | Yes. bishop merges only after the checks pass |
| A person approves risky changes | Yes, through `review_paths` (D6) |
| A test that fails without the change | Yes, the red check |
| Small diffs and labelled agent PRs | Yes, `max_diff_lines` and the `bishop:*` labels |

## Sources

See [research.md](research.md). The rules in this file are our own decisions.
