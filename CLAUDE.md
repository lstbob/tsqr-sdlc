# TownSquare (TSQR) workspace

This file applies to the TSQR `tsqr-*` repositories. Ignore it in other repositories. Paths in this file are relative to the folder that holds the `tsqr-*` repositories (`~/dev/tsqr` on the local computer).

## What TSQR is

TownSquare (TSQR) is a digital toolkit for neighbourhoods. Communities use it to share physical things and to organise mutual aid. It has four product areas:

- **Tool Library** (the core subdomain): members reserve, borrow, renew and return shared tools. Policies, fines, queues and repairs keep the sharing fair.
- **Soup Kitchen**: volunteer kitchens plan meal events, register guests, schedule volunteers and record donations.
- **Community Hub**: each community has a place on a map (Country → City → Neighbourhood → Community).
- **Learning**: members practise what they learn with recall, spaced reviews and mixed topics. The practices come from the book *Make It Stick* (Brown, Roediger, McDaniel, 2014).

One sign-in and identity backbone and a Support Portal sit under these areas. Each community is a tenant, and its data stays separate from other communities. Guest, donor and member data is sensitive.

The back end is well engineered. The front end is thin: most screens are placeholders, and `tsqr-support-ui` is a static mock-up. Notifications and cross-service events are raised but not delivered yet.

## Repositories

| Repo | Role | Stack |
|---|---|---|
| `tsqr-tool-lib` | Tool Library bounded context (core) | .NET 10, Dapper |
| `tsqr-soup-kitchen` | Soup Kitchen bounded context | .NET 10, Dapper |
| `tsqr-learning` | Learning bounded context (supporting) | .NET 10, Dapper |
| `tsqr-communities` | Communities and geography registry | .NET 10, Dapper |
| `tsqr-autheo` | Authentication: login, tokens, password reset | .NET 10, Dapper |
| `tsqr-identity` | User profiles, suspension, roles, permissions | .NET 10, Dapper |
| `tsqr-support` | Tickets, incidents, service status | .NET 10, Dapper |
| `tsqr-gateway` | YARP edge proxy and BFF aggregator, no domain logic | .NET 10, YARP |
| `tsqr-common` | Shared kernel: `TSQR.Common` and `TSQR.Common.WebApi` NuGet packages | .NET 10 |
| `tsqr-ui` | Main web app | Next.js, React |
| `tsqr-support-ui` | Support Portal | Angular |
| `tsqr-deploy` | Docker Compose stack, PostgreSQL init scripts, reusable CI workflows | Docker, GitHub Actions |
| `tsqr-sdlc` | Backlog, sprint process, issue definitions, sprint CLI, cross-repo test runner | Markdown, Python |
| `tsqr-domain` | Product, DDD and audit documents | Markdown |

`tsqr-tempalert` is **not** part of TSQR. It is an unrelated embedded C exercise, and it stays in `~/dev`, outside this folder.

All repos are on GitHub under `lstbob`. Use `gh` for issues and PRs.

## Documents to read first

Read the relevant document before you change a bounded context or plan work:

- `tsqr-domain/townsquare.md`: the product, its users, the roles, and the known problems.
- `tsqr-domain/domain-driven-design.md`: subdomains, context map, aggregates, invariants, state machines, domain events and the ubiquitous language.
- `tsqr-domain/thegoodandthebad-v3.md`: the latest design audit (2026-11-26), with open findings and a suggested order of work.
- `tsqr-sdlc/PROCESS.md` and `tsqr-sdlc/docs/SPRINT-WORKFLOW.md`: the development process.
- `tsqr-sdlc/docs/tsqr-common-messaging.md`: domain events, integration events and the outbox.
- `tsqr-autheo/docs/JWT-CONTRACT.md`: the token contract between services.
- `tsqr-deploy/README.md` and `tsqr-deploy/SECURITY.md`: the local stack, keys and audiences.

These documents describe the code at a date. Before you rely on a statement, make sure it is still true in the code.

## Architecture

- Each .NET service uses Clean Architecture with four projects: `Domain`, `Application`, `Infrastructure` and `WebApi`. Dependencies point inward. `Domain` depends on nothing except `TSQR.Common`.
- Each service has its own PostgreSQL 16 database. Services never read another service's database.
- Persistence is Dapper with `Npgsql`. Write explicit column lists and parameterised SQL. Never write `SELECT *` or build SQL by string concatenation.
- The gateway (`localhost:5000`) is the single entry point. It routes `/api/...` to the services and checks sign-in.
- Cross-service calls are synchronous HTTP today. Internal endpoints use the `X-Internal-Api-Key` header. The outbox exists, but no integration event flows through it yet.

### Authentication and authorisation

- Autheo signs access tokens with RS256 and a `kid`. Only autheo has the private key. All other services validate with the public key ring.
- The token claims are `sub` (canonical user id, UUID), `role`, `permission[]` and `community_id`. The `mbr` claim is retired.
- Each service validates its own audience: `tsqr-gateway` for the gateway and `tsqr-<service>` for each service. The gateway exchanges the user token for a service token through autheo's `/internal/auth/exchange`.
- Authorise by **permission**, never by role name. The permission catalogue is in `tsqr-common`.
- In the Tool Library, also check **ownership**: a caller acts only on their own loans and reservations unless they have a staff permission (`AccessGuard`).

## Domain rules

Keep these rules when you change code. They come from `domain-driven-design.md`.

1. **Users are not members.** A user can log in. A member is a person that a community verified to borrow. `sub` is the cross-service identity. `Member.Id` is a local integer. The Tool Library maps `sub` to `MemberId` through `MemberAccounts`.
2. **Tenancy.** The active community comes only from the signed `community_id` claim. If the claim is missing, return 403. Never fall back to community 1. Filter every read and write by tenant. Never change the tenant of an existing aggregate.
3. **One aggregate per command.** Each use case loads and saves one aggregate root. Side effects run through domain events that `DomainEventOrchestrator` dispatches inside the same transaction. Cross-context side effects go through the outbox.
4. **Errors are values.** Return `Result` or `Result<T>` with `ValidationError`, `NotFoundError` or `DomainError`. Do not throw exceptions for invariant failures.
5. **Factories.** Each aggregate has a validating `Create(...)` that returns `Result<T>`, and a separate `Rehydrate(...)` that loads from the database without validation. Do not add a public constructor without validation.
6. **State machines live in the aggregate.** Guard each transition in an aggregate method. Do not set a status from a handler or an update method.
7. **Building blocks.** Use the shared kernel from `TSQR.Common`: `Entity`, `ValueObject`, `IAggregateRoot` and typed integer ids. Do not copy them into a service.
8. **Read side.** Queries skip the domain model and return DTOs from SQL. Paginate every list. Do not page in memory.
9. **Concurrency.** Use PostgreSQL `xmin` as the row version on every update and delete. Return HTTP 409 on a conflict. Check the affected-row count.
10. **Soft delete.** Use `DeletedAt` and `DeletedBy` where the service already uses soft delete.
11. **Ubiquitous language.** Use the terms from section 11 of `domain-driven-design.md`. Some words have different meanings in different contexts, for example *Member*, *Event*, *Location* and *Suspend*. Name the context when you use one of them.

## Shared package (`tsqr-common`)

- Services use `TSQR.Common` and `TSQR.Common.WebApi` as NuGet packages from GitHub Packages (`nuget.pkg.github.com/lstbob`). A restore needs the `GITHUB_PACKAGES_TOKEN` environment variable.
- `tsqr-identity` is different: it uses a `ProjectReference` to the sibling `../tsqr-common` source.
- CI and Docker builds pack `tsqr-common` from source.
- To change the shared kernel, change `tsqr-common` first and increase its version. Then update the package version in each service that needs the change, in a separate PR per repo.

## Database changes

- The schema is in PostgreSQL init scripts in `tsqr-deploy/infra/`, named `NN-<service>-<topic>.sql` (for example `28-communities-natural-key-unique.sql`). Use the next free number.
- Make every script idempotent and additive. A script must never drop data, and it must be safe to run more than once.
- Add each new retrofit script to the upgrade list in `tsqr-deploy/README.md`.
- There is no migration runner yet (`tsqr-deploy#3`). Some services also keep a local `init.sql` (`tsqr-support/infra/init.sql`, `tsqr-tool-lib/src/TSQR.ToolLibrary.WebApi/docker/init.sql`). Keep them aligned with the deploy scripts.

## Build, test and run

- Test all services: `./tsqr-sdlc/scripts/test-all`. Limit with `--repo tsqr-support` or `--filter "FullyQualifiedName~Handler"`.
- Tests use xUnit with hand-written fakes. Do not add a mocking library.
- Integration tests (`tests/TSQR.<Name>.IntegrationTests/`, names that contain `Integration`) run against a PostgreSQL container (Testcontainers). Read the init scripts from the folder in `TSQR_DEPLOY_INFRA_DIR`, and fall back to the sibling folder `../tsqr-deploy/infra`. The shared CI sets the variable and the sibling link. Do not copy the scripts into the service repo.
- A failing test means the code is wrong: fix the code. Change a test only if the test itself is wrong, and say so in the PR description. Do not skip a failing test or tag it `@known-defect`.
- Run the full stack: `cd tsqr-deploy && ./up.sh`. An empty database gets an admin only when `TSQR_ADMIN_PASSWORD_HASH` is set in `tsqr-deploy/.env` (make the hash with `python3 scripts/hash-password.py`). E2E stacks create their own admin with a random password for each run (`TSQR_ADMIN_EMAIL`, `TSQR_ADMIN_PASSWORD`).

## Development process

- Before you plan or schedule a sprint, or create, estimate or split an issue, use the `tsqr-sprint-planning` skill.

### Branches, commits and PRs

- The branching strategy is git flow. `main` holds production releases, and `develop` is the integration branch. Do not commit to `main` or `develop` directly.
- Start work from `develop` as `feature/<issue>-<slug>`, or `bugfix/<issue>-<slug>` for a bug, and open the PR against `develop`.
- A service release is `release/<semver>` from `develop` (for example `release/0.1.0`, tag `v0.1.0`). A platform release across services is `release/<YYYY.MM.MICRO>` (for example `release/2026.12.1`). A hotfix is `hotfix/<version>` from `main`. Do not put `v` in a branch name.
- Make sure `develop` exists before you branch from it.
- For work that changes more than one repo, use the same branch name in each repo with the issue number after the slash (for example `feature/12-service-audiences`). Open one PR per repo and link them.
- Write commit subjects in imperative mood. PRs are squash-merged, and the subject ends with the PR number, for example `Enforce caller ownership on reservation and loan commands (#60)`.
- Each repo's CI calls a reusable workflow in `tsqr-deploy/.github/workflows/` (`dotnet-ci.yml` or `node-ci.yml`).

### End-to-end tests

- Each service owns its end-to-end (e2e) tests in its own repo. The .NET services use Gherkin features with Reqnroll (`tests/TSQR.<Name>.E2E/`). `tsqr-ui` uses Playwright in TypeScript in its own repo. Do not write UI tests in C#.
- A service's e2e tests run against the Docker stack, with that service from its branch and the other services from `develop`. Each service's pipeline runs only its own e2e tests.
- `tsqr-e2e` holds no test cases. It starts the full stack and runs every service's own e2e suite. Run it only before a production deploy, from a platform release branch `release/<YYYY.MM.MICRO>`.

### Quality gates

Before a PR is ready:

- The code compiles without new warnings.
- The existing tests pass, and new behaviour has tests.
- No `TODO`, `FIXME` or debug code remains.
- The Clean Architecture dependency direction is kept.
- No new public constructor exists without validation.
- Database scripts are idempotent and additive.

## Working in the repos

- Many repos have uncommitted work. Run `git status` before you edit, and never discard or overwrite changes that you did not make.
- Many repos are checked out on a feature branch, not on `main`. Make sure you are on the correct branch before you start.
- Never commit secrets. Keys and passwords come from `.env` in `tsqr-deploy` and from environment variables.
