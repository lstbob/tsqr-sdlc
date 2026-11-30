# Research: tests before and after the pull request

Research on 2026-11-30 for three questions. The findings come from search summaries of the sources below. The sources were not read in full.

## 1. Does CI need to run tests that the author already ran?

- Common practice runs the test suite in CI after the pull request (PR) opens. The CI platform manages this run. Manual runs are only a small set of smoke tests. [Octopus]
- A PR pipeline runs on a temporary merge of the source and the target branch. The result shows the merged code. [Atlassian]
- Fast tests run on each push. Slower tests run when the PR opens. [Atlassian], [Octopus]
- Security checks (static analysis, dependency checks, secret detection) run on every PR. No change skips them. [Apiiro]
- The sources do not say directly that local runs cannot be trusted. They show CI as the gate because it runs in a clean environment and reports on the PR.

Conclusion: Yes. Keep the local run for fast feedback. CI on the PR decides.

## 2. Should the tests run again for a release and a merge into main?

- In git flow, the final tests run on the release branch before the merge into `main`. Production deploys only after that merge. [Gearset], [AWS]
- GitLab calls its end-to-end suite "the last line of defense before changes are merged into the default branch". [GitLab E2E]
- Keep unit tests as the broad base. Keep end-to-end tests few and focused on critical user journeys. Smoke tests can block a deploy. [GitLab strategy]
- Contract tests between pairs of services are cheaper than end-to-end tests, but they do not replace them. Use both. [reflectoring], [TechBeacon]

Conclusion: Yes. The release PR runs CI again. The combined suite of all services runs from the release branches before a production deploy.

## 3. What changes for agentic development?

- An agent that says "all tests pass" gives no test result. The PR must show checks from a separate system. [Augment Code], [Slaptijack]
- Require a test that fails without the change, small diffs, and verification on the merge commit. [Slaptijack]
- An agent that opens PRs writes only to its own branches. It cannot merge, change branch protection, or read production secrets. [IoT Digital Twin PLM]
- Block self-merge for medium- and high-risk changes. A person approves new dependencies. [axonbuild], [Slaptijack]
- Label agent PRs and cap their size. [axonbuild]
- Treat repository content as untrusted input for an agent (prompt injection). [IoT Digital Twin PLM]

Note: these points come from practitioner blogs, not from a standards body. Treat them as community consensus.

Conclusion: Agentic and non-agentic work use the same gates. Agents add the rules for evidence, permissions, and human approval.

## Sources

- [Octopus: Enterprise CI/CD best practices, part 2](https://octopus.com/blog/enterprise-ci-cd-best-practices-part-2)
- [Atlassian: Level up your code review with continuous integration](https://www.atlassian.com/blog/it-teams/level-up-your-code-review-with-continuous-integration)
- [Apiiro: Continuous integration testing](https://apiiro.com/glossary/continuous-integration-testing)
- [Gearset: The Gitflow branching strategy in pipelines](https://docs.gearset.com/en/articles/14151578-the-gitflow-branching-strategy-in-pipelines)
- [AWS Prescriptive Guidance: Testing environment](https://docs.aws.amazon.com/prescriptive-guidance/latest/choosing-git-branch-approach/testing-environment.html)
- [GitLab: End-to-end testing](https://docs.gitlab.com/development/testing_guide/end_to_end/) (GitLab E2E)
- [GitLab: Testing strategy](https://docs.gitlab.com/development/testing_guide/testing_strategy/) (GitLab strategy)
- [reflectoring.io: 7 reasons to choose consumer-driven contract tests over end-to-end tests](https://reflectoring.io/7-reasons-for-consumer-driven-contracts/)
- [TechBeacon: End-to-end vs. contract-based testing](https://techbeacon.com/app-dev-testing/end-end-vs-contract-based-testing-how-choose)
- [Augment Code: Can AI agents safely approve pull requests?](https://www.augmentcode.com/guides/ai-agents-pull-request-approval-guardrails)
- [Slaptijack: Designing guardrails for AI-generated pull requests](https://slaptijack.com/articles/designing-guardrails-for-ai-generated-pull-requests.html)
- [axonbuild: Guardrails for AI coding agents](https://axonbuild.com/blog/guardrails-for-ai-coding-agents/)
- [IoT Digital Twin PLM: AI-generated code in CI/CD](https://iotdigitaltwinplm.com/ai-generated-code-cicd-guardrails-devsecops-pipeline-2026/)

The decisions in README.md are our own conclusions from these findings.
