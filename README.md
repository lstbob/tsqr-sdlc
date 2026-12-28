# tsqr-sdlc

SDLC artifacts for the **TSQR (TownsSquare)** platform — backlog, sprints, issue definitions, ADRs, and process documentation across all microservices.

- **[Project Board](https://github.com/users/lstbob/projects/4)**
- **[Current Sprint](https://github.com/users/lstbob/projects/4/views/1)**
- **[Next Sprint](https://github.com/users/lstbob/projects/4/views/2)**
- **[Sprint Workflow Runbook](docs/SPRINT-WORKFLOW.md)**

---

## Repository Structure

```
tsqr-sdlc/
├── README.md
├── PROCESS.md
├── bishop-issues-log/         # Infrastructure issues that stopped bishop runs
├── docs/                      # Sprint workflow, testing strategy, and how-to docs
├── issues/                    # Canonical issue definitions by repo
│   ├── tsqr-tool-lib/
│   ├── tsqr-communities/
│   ├── tsqr-soup-kitchen/
│   ├── tsqr-identity/
│   ├── tsqr-autheo/
│   └── tsqr-support/
├── scripts/                   # Sprint scheduler CLI and alert script
├── sprints/                   # Snapshots and iteration backups
├── rfcs/                      # (future)
├── adrs/                      # (future)
└── templates/                 # (future)
```

---

## Agentic workflow (bishop)

[bishop](https://github.com/lstbob/bishop) takes an issue with the label `bishop` to a reviewed pull request (PR), merges it, and releases `develop` into `main`. Since bishop 0.7.11 (2026-12-01) the work runs in GitHub Actions, so no local computer is necessary.

**Start work on an issue**

1. Add the label `bishop` to the issue, in the browser or in the GitHub phone app.
2. The cloud watcher takes the issue in 2 minutes or less and sets `bishop:in-progress`.
3. bishop writes one status comment on the issue and edits it after each step.

**Where the work runs**

| Label on the issue | Watcher |
|---|---|
| `bishop` | The cloud watcher: the workflow `bishop-cloud` in lstbob/bishop |
| `bishop` and `bishop:local` | The local watcher: the service `bishop-watch` on the developer computer |

**What a person must do**

- If the PR changes a file in `review_paths` (for example authorization code or settings files), bishop does not merge it. bishop sets `bishop:ready` and opens an alert issue in lstbob/bishop, so GitHub sends an email. Review and merge the PR. bishop then releases it and closes the issue.
- If bishop pauses at 70% of the Claude usage limit, add the label `bishop:approve` to the paused issue.
- If the cloud watcher stopped (no active run of `bishop-cloud`), start the workflow by hand from the Actions tab of lstbob/bishop.

**Where to see the state**

- The status comment and the labels on the issue.
- The page of the active `bishop-cloud` run in lstbob/bishop. GitHub gives the log only after the run ends.
- bishop-monitor on the developer computer (http://127.0.0.1:4310): the Cloud section shows the cloud runs and their steps, and the Local section shows the local runs.

The rules for the agent are in [docs/testing-strategy/agentic-development.md](docs/testing-strategy/agentic-development.md).

---

## bishop issues log

[`bishop-issues-log/`](bishop-issues-log/README.md) records the infrastructure and configuration issues that stopped bishop runs: tokens, permissions, pipeline configuration, the e2e test environment, dependencies, and defects in bishop itself. Each entry gives the cause, the effect, the fix, and the links. Read it before you change the CI workflows, the e2e stack, or the secrets of a repo. Add an entry when a bishop run stops for a reason outside the product code. Issues with the label `bishop:local` run on the local bishop watcher; all other labeled issues run in GitHub Actions.

---

## Sprint Backlog (Sprints 11–20, capacity 40 SP per 2-week sprint)

**Capacity:** 1 developer, **40 SP** per sprint, and no single issue larger than **5 SP**. The measured speed in Sprints 9 and 10 was about 110 SP per sprint, so 40 SP leaves room for review, QA and unplanned fixes.

> **Note:** Parent epics stay without a sprint. Only their sub-issues and standalone issues get a sprint. Done issues keep their sprint, so the board records what each sprint delivered.

**Delivery record:** Sprint 10 (Nov 13–26) closed 41 board items: 113 SP of leaf work, without parent issues. The 2026-10-29 plan put 60 issues into sprints; 40 of them (199 SP) closed before their planned sprint started.

**Current state (2026-12-28):** the 51 human review issues of [domain#18](https://github.com/lstbob/tsqr-domain/issues/18) (142 SP) are scheduled in Sprints 14–19, next to the open audit v3.5 work (`tsqr-domain/thegoodandthebad-v3.5.md`). A person does each review, so these issues do not get a `bishop` label. The tables of Sprints 14–20 show the board on this date. A ✅ marks an issue that is closed on GitHub.

**Closed before Sprint 14:** 8 items from the earlier Sprint 14 plan (32 SP) closed between 2026-12-13 and 2026-12-22, so they are not in an active sprint: common [#18](https://github.com/lstbob/tsqr-common/issues/18) and [#19](https://github.com/lstbob/tsqr-common/issues/19), deploy [#41](https://github.com/lstbob/tsqr-deploy/issues/41) and [#42](https://github.com/lstbob/tsqr-deploy/issues/42), identity [#21](https://github.com/lstbob/tsqr-identity/issues/21) and [#22](https://github.com/lstbob/tsqr-identity/issues/22), and tool-lib [#72](https://github.com/lstbob/tsqr-tool-lib/issues/72) and [#76](https://github.com/lstbob/tsqr-tool-lib/issues/76).

**Sprint 12 closed early (2026-12-13):** all 10 items (34 SP) are done. Sprint 12 ended on 2026-12-12, and Sprint 13 started on 2026-12-13. Each later sprint moved 12 days earlier.

**Identity contract:** [`sub` is the canonical cross-service identity](https://github.com/lstbob/tsqr-autheo/blob/main/docs/JWT-CONTRACT.md); the `mbr` claim is retired. Each service validates its own audience (`tsqr-<service>`); the gateway exchanges the user token for a service token.

### Sprint 11 (Nov 27–Dec 10) — 34/40 SP
| Item | SP | Priority | Repo |
|------|----|----------|------|
| [Bug] Guard repair and lost transitions and release the item when the queue is empty ✅ | 5 | P1 | tool-lib [#75](https://github.com/lstbob/tsqr-tool-lib/issues/75) |
| [Tech] Per-service JWT audience / token exchange ✅ | 5 | — | autheo [#20](https://github.com/lstbob/tsqr-autheo/issues/20) |
| [Bug] Refuse to sign tokens with HS256 outside Development ✅ | 1 | P0 | autheo [#23](https://github.com/lstbob/tsqr-autheo/issues/23) |
| [Bug] Remove the HS256 fallback from shared JWT validation ✅ | 2 | P0 | common [#12](https://github.com/lstbob/tsqr-common/issues/12) |
| [Bug] Stop the static role map from widening explicit token permissions ✅ | 2 | P0 | common [#13](https://github.com/lstbob/tsqr-common/issues/13) |
| [Bug] Remove the commit retry that commits an empty transaction ✅ | 1 | P0 | communities [#32](https://github.com/lstbob/tsqr-communities/issues/32) |
| [Bug] Stop logging reset and confirmation tokens in Production ✅ | 2 | P0 | deploy [#29](https://github.com/lstbob/tsqr-deploy/issues/29) |
| [Bug] Deny by default at the gateway: FallbackPolicy, rate limiter and route-contract test ✅ | 5 | P0 | gateway [#12](https://github.com/lstbob/tsqr-gateway/issues/12) |
| [Bug] Delete and rotate the committed identity Jwt:Key ✅ | 1 | P0 | identity [#18](https://github.com/lstbob/tsqr-identity/issues/18) |
| [Bug] Close ticket and incident data exposure and the community-1 fallback ✅ | 5 | P0 | support [#19](https://github.com/lstbob/tsqr-support/issues/19) |
| [Bug] End the active loan and calculate the fine on return ✅ | 5 | P0 | tool-lib [#73](https://github.com/lstbob/tsqr-tool-lib/issues/73) |

### Sprint 12 (Dec 11–Dec 12, closed early) — 34/40 SP
| Item | SP | Priority | Repo |
|------|----|----------|------|
| [Tech] Add a CommunityId value object and ITenantContext with 403 on a missing claim ✅ | 3 | P0 | common [#15](https://github.com/lstbob/tsqr-common/issues/15) |
| [Bug] Complete the reservation on loan and enforce the queue order ✅ | 5 | P0 | tool-lib [#74](https://github.com/lstbob/tsqr-tool-lib/issues/74) |
| [Story] Raise the credential policy: PBKDF2 600 000, 12-character minimum, account lockout, revoke on reset ✅ | 5 | P1 | autheo [#24](https://github.com/lstbob/tsqr-autheo/issues/24) |
| [Bug] Trust forwarded headers only from the gateway network so the rate limiter is per client ✅ | 3 | P1 | common [#14](https://github.com/lstbob/tsqr-common/issues/14) |
| [Bug] Restrict community updates to the coordinators of that community ✅ | 2 | P1 | communities [#29](https://github.com/lstbob/tsqr-communities/issues/29) |
| [Infra] Use one least-privilege PostgreSQL role per service ✅ | 3 | P1 | deploy [#30](https://github.com/lstbob/tsqr-deploy/issues/30) |
| [Infra] Run every container as non-root with a hardened compose profile ✅ | 5 | P1 | deploy [#31](https://github.com/lstbob/tsqr-deploy/issues/31) |
| [Bug] Validate avatar ids and file content ✅ | 2 | P1 | identity [#19](https://github.com/lstbob/tsqr-identity/issues/19) |
| [Bug] Add soup-kitchen permissions for writes and guest reads ✅ | 3 | P1 | soup-kitchen [#33](https://github.com/lstbob/tsqr-soup-kitchen/issues/33) |
| [Bug] Take actor ids from the token and guard renew and return ✅ | 3 | P1 | tool-lib [#67](https://github.com/lstbob/tsqr-tool-lib/issues/67) |

### Sprint 13 (Dec 13–Dec 26) — 32/40 SP
| Item | SP | Priority | Repo |
|------|----|----------|------|
| [Tech] Issue token permissions from identity role grants of the active community ✅ | 5 | P1 | autheo [#26](https://github.com/lstbob/tsqr-autheo/issues/26) |
| [Infra] Bind published ports to localhost and split the compose network ✅ | 2 | P1 | deploy [#32](https://github.com/lstbob/tsqr-deploy/issues/32) |
| [Infra] Pin images and actions, and add Dependabot, CodeQL and image scanning ✅ | 5 | P1 | deploy [#34](https://github.com/lstbob/tsqr-deploy/issues/34) |
| [Infra] Fail CI on vulnerable packages and new warnings ✅ | 2 | P1 | deploy [#35](https://github.com/lstbob/tsqr-deploy/issues/35) |
| [Infra] Add a database backup job and a tested restore runbook ✅ | 3 | P1 | deploy [#37](https://github.com/lstbob/tsqr-deploy/issues/37) |
| [Infra] Mount secrets as files and use one environment policy ✅ | 3 | P1 | deploy [#40](https://github.com/lstbob/tsqr-deploy/issues/40) |
| [Tech] ADR: one IAM authority and community-scoped role grants ✅ | 2 | P1 | domain [#7](https://github.com/lstbob/tsqr-domain/issues/7) |
| [Tech] Scope tool-lib reads and writes by tenant through ITenantContext ✅ | 5 | P1 | tool-lib [#68](https://github.com/lstbob/tsqr-tool-lib/issues/68) |
| [Story] Model fine payment and waiver as a fine ledger ✅ | 4 | P1 | tool-lib [#71](https://github.com/lstbob/tsqr-tool-lib/issues/71) |
| [Infra] Fine ledger — tables and backfill ✅ | 1 | P1 | deploy [#166](https://github.com/lstbob/tsqr-deploy/issues/166) |

### Sprint 14 (Dec 27–Jan 9) — 40/40 SP
| Item | SP | Priority | Repo |
|------|----|----------|------|
| [Tech] Human review: Autheo Domain layer | 2 | P1 | autheo [#123](https://github.com/lstbob/tsqr-autheo/issues/123) |
| [Tech] Human review: Autheo Application layer | 3 | P1 | autheo [#124](https://github.com/lstbob/tsqr-autheo/issues/124) |
| [Tech] Human review: Autheo Infrastructure layer | 2 | P1 | autheo [#125](https://github.com/lstbob/tsqr-autheo/issues/125) |
| [Tech] Human review: Autheo WebApi layer | 2 | P1 | autheo [#126](https://github.com/lstbob/tsqr-autheo/issues/126) |
| [Bug] Let parallel sign-ins of the same user succeed instead of returning 409 ✅ | 2 | P1 | autheo [#29](https://github.com/lstbob/tsqr-autheo/issues/29) |
| [Tech] Human review: Common kernel package (TSQR.Common) | 2 | P1 | common [#88](https://github.com/lstbob/tsqr-common/issues/88) |
| [Tech] Human review: Common WebApi package (TSQR.Common.WebApi) | 3 | P1 | common [#89](https://github.com/lstbob/tsqr-common/issues/89) |
| [Tech] Human review: Common Persistence package and build files | 2 | P1 | common [#90](https://github.com/lstbob/tsqr-common/issues/90) |
| [Tech] Human review: Common RabbitMQ package (TSQR.Common.Messaging.RabbitMq) | 2 | P1 | common [#91](https://github.com/lstbob/tsqr-common/issues/91) |
| [Tech] Human review: Gateway project (edge proxy and BFF) | 2 | P1 | gateway [#94](https://github.com/lstbob/tsqr-gateway/issues/94) |
| [Tech] Human review: Identity Domain layer | 2 | P1 | identity [#90](https://github.com/lstbob/tsqr-identity/issues/90) |
| [Tech] Human review: Identity Application layer | 2 | P1 | identity [#91](https://github.com/lstbob/tsqr-identity/issues/91) |
| [Tech] Human review: Identity Infrastructure layer | 3 | P1 | identity [#92](https://github.com/lstbob/tsqr-identity/issues/92) |
| [Bug] Let regular members borrow with a tools.borrow permission ✅ | 3 | P1 | tool-lib [#77](https://github.com/lstbob/tsqr-tool-lib/issues/77) |
| [Tech] Human review: Learning Application layer | 1 | P2 | learning [#48](https://github.com/lstbob/tsqr-learning/issues/48) |
| [Tech] 34a — Split Donation out of the Event aggregate ✅ | 2 | P2 | soup-kitchen [#82](https://github.com/lstbob/tsqr-soup-kitchen/issues/82) |
| [Tech] 34b — Split volunteer shifts out of the Event aggregate | 3 | P2 | soup-kitchen [#83](https://github.com/lstbob/tsqr-soup-kitchen/issues/83) |
| [Tech] Remove the dead tool-lib model: Location, Country, unused services and NoSQL contracts ✅ | 2 | P2 | tool-lib [#70](https://github.com/lstbob/tsqr-tool-lib/issues/70) |

### Sprint 15 (Jan 10–Jan 23) — 40/40 SP
| Item | SP | Priority | Repo |
|------|----|----------|------|
| [Tech] Add the tsqr_support migrations for ticket comments and audit fields ✅ | 1 | P1 | deploy [#211](https://github.com/lstbob/tsqr-deploy/issues/211) |
| [Tech] Forward the ticket comment endpoints to the support service ✅ | 1 | P1 | gateway [#80](https://github.com/lstbob/tsqr-gateway/issues/80) |
| [Tech] Human review: Identity WebApi layer | 2 | P1 | identity [#93](https://github.com/lstbob/tsqr-identity/issues/93) |
| [Tech] 6a — Add ticket comments ✅ | 3 | P1 | support [#20](https://github.com/lstbob/tsqr-support/issues/20) |
| [Tech] 6b — Add ticket attachments with size and type limits ✅ | 3 | P1 | support [#21](https://github.com/lstbob/tsqr-support/issues/21) |
| [Tech] 6c — Add ResolvedBy, ClosedBy and LastModified audit fields to tickets ✅ | 2 | P1 | support [#22](https://github.com/lstbob/tsqr-support/issues/22) |
| [Tech] Human review: Tool Library Domain layer | 5 | P1 | tool-lib [#185](https://github.com/lstbob/tsqr-tool-lib/issues/185) |
| [Tech] Human review: Tool Library Application layer | 5 | P1 | tool-lib [#186](https://github.com/lstbob/tsqr-tool-lib/issues/186) |
| [Tech] Replace the shared internal API key with per-caller service credentials ✅ | 3 | P2 | autheo [#25](https://github.com/lstbob/tsqr-autheo/issues/25) |
| [Tech] Make Communities the owner of community membership | 5 | P2 | communities [#30](https://github.com/lstbob/tsqr-communities/issues/30) |
| [Tech] Write a personal-data inventory with retention and erasure rules | 3 | P2 | domain [#6](https://github.com/lstbob/tsqr-domain/issues/6) |
| [Tech] Send security response headers at the edge ✅ | 2 | P2 | gateway [#13](https://github.com/lstbob/tsqr-gateway/issues/13) |
| [Tech] Reduce Member to borrower facts with one membership state machine | 5 | P2 | tool-lib [#69](https://github.com/lstbob/tsqr-tool-lib/issues/69) |

### Sprint 16 (Jan 24–Feb 6) — 40/40 SP
| Item | SP | Priority | Repo |
|------|----|----------|------|
| [Tech] Human review: Tool Library Infrastructure layer | 5 | P1 | tool-lib [#187](https://github.com/lstbob/tsqr-tool-lib/issues/187) |
| [Tech] Give integration events stable names and versions | 3 | P2 | common [#16](https://github.com/lstbob/tsqr-common/issues/16) |
| [Tech] Split liveness and readiness health checks | 2 | P2 | common [#17](https://github.com/lstbob/tsqr-common/issues/17) |
| [Tech] Provide one internal API key authentication handler | 2 | P2 | common [#20](https://github.com/lstbob/tsqr-common/issues/20) |
| [Tech] Tighten shared-kernel encapsulation and allow record value objects | 3 | P2 | common [#21](https://github.com/lstbob/tsqr-common/issues/21) |
| [Tech] Return Result instead of exceptions in the communities domain | 2 | P2 | communities [#31](https://github.com/lstbob/tsqr-communities/issues/31) |
| [Tech] Human review: Communities Domain layer | 2 | P2 | communities [#78](https://github.com/lstbob/tsqr-communities/issues/78) |
| [Infra] Add a TLS-terminating edge proxy with HSTS | 3 | P2 | deploy [#33](https://github.com/lstbob/tsqr-deploy/issues/33) |
| [Infra] Add .dockerignore everywhere and build tsqr-common once per pipeline | 2 | P2 | deploy [#36](https://github.com/lstbob/tsqr-deploy/issues/36) |
| [Infra] Persist identity avatars on a named volume ✅ | 1 | P2 | deploy [#38](https://github.com/lstbob/tsqr-deploy/issues/38) |
| [Infra] Add an OpenTelemetry collector and a trace backend profile | 3 | P2 | deploy [#39](https://github.com/lstbob/tsqr-deploy/issues/39) |
| [Tech] Use typed resilient HTTP clients in the BFF and validate service URLs at startup | 3 | P2 | gateway [#14](https://github.com/lstbob/tsqr-gateway/issues/14) |
| [Tech] Move avatar and profile logic from ProfileController into commands | 3 | P2 | identity [#20](https://github.com/lstbob/tsqr-identity/issues/20) |
| [Tech] Inject TimeProvider and pass the time into aggregate methods | 3 | P2 | tool-lib [#78](https://github.com/lstbob/tsqr-tool-lib/issues/78) |
| [Tech] Add Directory.Build.props and an architecture test, and fix the 34 CS8618 warnings | 3 | P2 | tool-lib [#79](https://github.com/lstbob/tsqr-tool-lib/issues/79) |

### Sprint 17 (Feb 7–Feb 20) — 40/40 SP
| Item | SP | Priority | Repo |
|------|----|----------|------|
| [Tech] Human review: Tool Library WebApi layer | 5 | P1 | tool-lib [#188](https://github.com/lstbob/tsqr-tool-lib/issues/188) |
| [Tech] Human review: Communities Application layer | 2 | P2 | communities [#79](https://github.com/lstbob/tsqr-communities/issues/79) |
| [Tech] Human review: Communities Infrastructure layer | 3 | P2 | communities [#80](https://github.com/lstbob/tsqr-communities/issues/80) |
| [Tech] Human review: Communities WebApi layer | 2 | P2 | communities [#81](https://github.com/lstbob/tsqr-communities/issues/81) |
| [Tech] Human review: Deploy stack: Compose, RabbitMQ and scripts | 3 | P2 | deploy [#260](https://github.com/lstbob/tsqr-deploy/issues/260) |
| [Tech] Human review: Deploy CI workflows and templates | 2 | P2 | deploy [#262](https://github.com/lstbob/tsqr-deploy/issues/262) |
| [Tech] Human review: E2E release runner | 1 | P2 | e2e [#25](https://github.com/lstbob/tsqr-e2e/issues/25) |
| [Tech] Human review: Learning Domain layer | 2 | P2 | learning [#47](https://github.com/lstbob/tsqr-learning/issues/47) |
| [Tech] Human review: Learning Infrastructure layer | 2 | P2 | learning [#49](https://github.com/lstbob/tsqr-learning/issues/49) |
| [Tech] Human review: Learning WebApi layer | 2 | P2 | learning [#50](https://github.com/lstbob/tsqr-learning/issues/50) |
| [Tech] Human review: Soup Kitchen Domain layer | 2 | P2 | soup-kitchen [#89](https://github.com/lstbob/tsqr-soup-kitchen/issues/89) |
| [Tech] Human review: Soup Kitchen Application layer | 2 | P2 | soup-kitchen [#90](https://github.com/lstbob/tsqr-soup-kitchen/issues/90) |
| [Tech] Human review: Soup Kitchen Infrastructure layer | 2 | P2 | soup-kitchen [#91](https://github.com/lstbob/tsqr-soup-kitchen/issues/91) |
| [Tech] Human review: Soup Kitchen WebApi layer | 2 | P2 | soup-kitchen [#92](https://github.com/lstbob/tsqr-soup-kitchen/issues/92) |
| [Tech] Human review: Support Domain layer | 2 | P2 | support [#77](https://github.com/lstbob/tsqr-support/issues/77) |
| [Tech] Human review: Support Application layer | 2 | P2 | support [#78](https://github.com/lstbob/tsqr-support/issues/78) |
| [Tech] Human review: Support Infrastructure layer | 2 | P2 | support [#79](https://github.com/lstbob/tsqr-support/issues/79) |
| [Tech] Human review: Support WebApi layer | 2 | P2 | support [#80](https://github.com/lstbob/tsqr-support/issues/80) |

### Sprint 18 (Feb 21–Mar 6) — 39/40 SP
| Item | SP | Priority | Repo |
|------|----|----------|------|
| [Tech] Human review: Deploy database scripts and migrations | 5 | P2 | deploy [#261](https://github.com/lstbob/tsqr-deploy/issues/261) |
| [Tech] Human review: Deploy e2e runner, features and test template | 5 | P2 | deploy [#263](https://github.com/lstbob/tsqr-deploy/issues/263) |
| [Tech] Human review: Deploy database checks | 5 | P2 | deploy [#264](https://github.com/lstbob/tsqr-deploy/issues/264) |
| [Tech] Human review: Deploy container, network and secrets checks | 3 | P2 | deploy [#265](https://github.com/lstbob/tsqr-deploy/issues/265) |
| [Tech] Human review: Deploy RabbitMQ, supply-chain and service checks | 5 | P2 | deploy [#266](https://github.com/lstbob/tsqr-deploy/issues/266) |
| [Tech] Human review: UI sign-in, API proxy and shared code | 5 | P2 | ui [#40](https://github.com/lstbob/tsqr-ui/issues/40) |
| [Tech] Human review: UI Tool Library pages | 3 | P2 | ui [#41](https://github.com/lstbob/tsqr-ui/issues/41) |
| [Tech] Human review: UI Soup Kitchen pages | 3 | P2 | ui [#42](https://github.com/lstbob/tsqr-ui/issues/42) |
| [Tech] Human review: UI Communities and Learning pages | 3 | P2 | ui [#43](https://github.com/lstbob/tsqr-ui/issues/43) |
| [Tech] Human review: UI end-to-end tests and build files | 2 | P2 | ui [#44](https://github.com/lstbob/tsqr-ui/issues/44) |

### Sprint 19 (Mar 7–Mar 20) — 16/40 SP
| Item | SP | Priority | Repo |
|------|----|----------|------|
| [Tech] Human review: Dashboard web app | 2 | P2 | dashboard [#15](https://github.com/lstbob/tsqr-dashboard/issues/15) |
| [Tech] Human review: Dashboard server, tests and build files | 3 | P2 | dashboard [#16](https://github.com/lstbob/tsqr-dashboard/issues/16) |
| [Tech] Human review: SDLC sprint tools, workflows and tests | 5 | P2 | sdlc [#60](https://github.com/lstbob/tsqr-sdlc/issues/60) |
| [Tech] Human review: Support Portal app | 3 | P2 | support-ui [#44](https://github.com/lstbob/tsqr-support-ui/issues/44) |
| [Tech] Human review: Support Portal end-to-end tests and build files | 3 | P2 | support-ui [#45](https://github.com/lstbob/tsqr-support-ui/issues/45) |

### Sprint 20 (Mar 21–Apr 3) — 0/40 SP

Empty.

**Scheduled: 79 items, 215 SP** in Sprints 14–19. Sprint 19 has 24 SP free, and Sprint 20 is empty. `defer` uses this space and adds more iterations when needed.

### Backlog (unscheduled)

The board has 20 open Backlog items (247 SP) on 2026-12-28. The table lists the parent issues and one placeholder. Parent issues are tracked by **Sub-issues progress**:

| Epic | Repo |
|------|------|
| [Tech] Adopt DB migration runner (DbUp/FluentMigrator); no `IF NOT EXISTS`/no version table today | deploy [#3](https://github.com/lstbob/tsqr-deploy/issues/3) |
| Fixing AI slop | domain [#1](https://github.com/lstbob/tsqr-domain/issues/1) |
| [Epic] Audit v3.5: security hardening | domain [#2](https://github.com/lstbob/tsqr-domain/issues/2) |
| [Epic] Audit v3.5: domain model (DDD) corrections | domain [#3](https://github.com/lstbob/tsqr-domain/issues/3) |
| [Epic] Audit v3.5: infrastructure, deployment and database | domain [#4](https://github.com/lstbob/tsqr-domain/issues/4) |
| [Epic] Audit v3.5: C# and design-pattern improvements | domain [#5](https://github.com/lstbob/tsqr-domain/issues/5) |
| [Epic] Reviewing-fixing slop | domain [#18](https://github.com/lstbob/tsqr-domain/issues/18) |
| [Tech] Introduce Entity base + IAggregateRoot + value objects (fixes audit §8 foundation) | identity [#6](https://github.com/lstbob/tsqr-identity/issues/6) |
| [Tech] Split Donation and volunteer shifts out of the Event aggregate | soup-kitchen [#34](https://github.com/lstbob/tsqr-soup-kitchen/issues/34) |
| [Tech] Ticket state machine + Incident aggregate + Comments/Attachments + pagination | support [#6](https://github.com/lstbob/tsqr-support/issues/6) |
| [Epic] Close the tool-lib circulation loop (Part of lstbob/tsqr-domain#3) | tool-lib [#66](https://github.com/lstbob/tsqr-tool-lib/issues/66) |

`tsqr-domain#1` is an unestimated placeholder that needs triage.

---

## Rescheduling & sprint workflow

The `scripts/sprint` CLI enforces the 40 SP capacity and the 5 SP item limit, and cascades changes. It is a dry-run by default; add `--apply` to write.

> **Full runbook:** see **[docs/SPRINT-WORKFLOW.md](docs/SPRINT-WORKFLOW.md)** for step-by-step add/defer/move/rebalance instructions, recipes, and troubleshooting.

```bash
./scripts/sprint status                  # per-sprint load and capacity
./scripts/sprint audit                   # epics, oversized items, missing estimates
./scripts/sprint add <repo>#<num> --to 9 # add a backlog item (dry run)
./scripts/sprint defer <repo>#<num>      # defer to next sprint + cascade (dry run)
./scripts/sprint move <repo>#<num> --to 12
./scripts/sprint rebalance --from 9
./scripts/sprint extend --count 1
```

**`defer` behaviour:** moves the item to the next sprint, shifts every item in later sprints forward one iteration, and refuses to place an item larger than the capacity. If the last sprint overflows, it adds a new iteration first (with a config backup).

**`add` behaviour:** puts an unscheduled backlog item into a sprint, refusing if the item or the destination exceeds capacity.

**Authentication:** the CLI uses `gh` and needs the `project` scope. In GitHub Actions, set `GH_TOKEN` to a PAT with `project` + `repo` scopes.

---

## Testing

The [testing and release strategy](docs/testing-strategy/README.md) describes which tests run where (agent loop, pull request, release, deploy) and why.

Each service owns its test project under `tests/` and uses the same stack:
xUnit 2.9.3, `Microsoft.NET.Test.Sdk` 17.14.1, `xunit.runner.visualstudio`
3.1.4, and `coverlet.collector` 6.0.4. Domain invariants, persistence adapters,
and command handlers are covered with hand-written fakes (no mocking library).

Run every discovered suite from the workspace:

```bash
./scripts/test-all                                  # all affected repos
./scripts/test-all --repo tsqr-support              # one repo
./scripts/test-all --repo tsqr-support --repo tsqr-gateway
./scripts/test-all --filter "FullyQualifiedName~Handler"
```

The runner discovers `tests/**/*.csproj`, so a new test project is picked up
automatically. It exits non-zero if any suite fails. Repositories checked out
on an older branch without the test project are reported as `SKIP`.

---

## Sprint-end alerts

`.github/workflows/sprint-alert.yml` runs daily at 05:17 UTC. When an iteration ends within 2 days and still has open items, it creates an issue in this repo assigned to `@lstbob` with a checklist. The workflow token writes the issue, so the author is `github-actions[bot]` and GitHub sends the assignment email — no custom mail server.

If an alert issue for that sprint is already open, the workflow updates it instead of creating a duplicate. When the alert changes, the bot adds a comment, and GitHub sends an email for the comment. `PROJECT_TOKEN` is used only for the project board queries.

When the sprint of an open alert has no more open items, the workflow closes the alert with a comment. This also applies to an alert of a sprint that ended earlier.

**Setup (one-time):**

1. Create a classic PAT with `project` and `repo` scopes.
2. Store it as a repository secret:

   ```bash
   gh secret set PROJECT_TOKEN -R lstbob/tsqr-sdlc
   ```

3. (Optional) adjust the default alert window in `.github/workflows/sprint-alert.yml`, or pass `alert_days` when running the workflow manually.

---

## Parent Issues & Sub-issues

No open parent issues remain. The tool-library, identity, soup-kitchen, and support grouping issues were closed after their sub-issues shipped. Remaining work is tracked as standalone follow-ups.

---

## Field Values

All board items use:

| Field | Values Used |
|-------|-------------|
| **Sprint** (bob-sprint) | Sprint 9–20; empty for the Backlog |
| **Priority** | P0 (critical), P1 (high), P2 (medium) |
| **Size** | XS, S, M, L, XL |
| **Estimate(SP)** | 1, 2, 3, 5, 8, 13 (Fibonacci) |
| **Status** | Backlog / In progress / In review / Ready For QA / In QA / Done |
| **Sub-issues progress** | Auto-computed by GitHub |
