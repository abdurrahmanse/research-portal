# Architecture overview and alignment

## Sources of truth

| Document                                                              | Governs                                                                           |
| --------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| [Functional architecture](University_Research_Portal_Architecture.md) | Scope, roles, modules M01 to M20, research lifecycle, governance                  |
| [Technical blueprint](University_Research_Technical_Architecture.md)  | Technology, repository layout, packages, security, files, design system, delivery |

Every other document follows these two. If something here disagrees with them,
the blueprints win, except where an accepted [decision record](#decision-records)
says otherwise. The blueprints describe the **target**. This page records how far
the repository has come.

The technical blueprint was written before the repository was inspected, and says
that nothing had been installed or tested. For the current state, use this page.

## Decision records

| ADR                                            | Decision                                                     |
| ---------------------------------------------- | ------------------------------------------------------------ |
| [0001](adr/0001-backend-location.md)           | The backend lives in `apps/api`, not a root `api/`           |
| [0002](adr/0002-redis-for-codes-and-limits.md) | Redis holds one-time codes, login challenges and rate limits |
| [0004](adr/0004-no-src-directory.md)           | Apps and packages do not use `src` directories               |
| [0003](adr/0003-english-only.md)               | The project is English only                                  |

## System

One FastAPI modular monolith owns authorization, workflow decisions and data.
Next.js applications handle presentation. REST and OpenAPI form the boundary.

```mermaid
flowchart TD
    U[Faculty browser] --> G[Same-origin gateway]
    G --> A[apps/auth]
    G --> P[apps/portal]
    G --> C[apps/admin]
    G --> F[apps/api: FastAPI]
    F --> D[(Local PostgreSQL)]
    F --> R[(Local Redis)]
    W[Email worker] --> D
    W --> E[Brevo email]
    F --> S[Private file storage, planned]
```

In development, the portal on port 3001 is the gateway: it forwards `/auth/*` to
the auth app (3000), `/admin/*` to the admin app (3002) and `/api/*` to FastAPI
(8000). The API queues email in PostgreSQL and a separate worker delivers it.

Students are records and never sign in. Faculty, supervisor and committee
workspaces live in the portal and differ by permissions.

### Production gateway

A reverse proxy should be the public entry point. It must use HTTPS, send `/api/`
**directly** to Uvicorn, and **overwrite** `X-Forwarded-For` with the real client
address (in Nginx, `proxy_set_header X-Forwarded-For $remote_addr;`). Then start
Uvicorn with `--proxy-headers --forwarded-allow-ips <proxy address>`.

The Next.js rewrite passes a client's own `X-Forwarded-For` through unchanged.
In development the API therefore runs with `--no-proxy-headers`, so all clients
share one address and one set of per-address limits.

## Alignment with the blueprints

Module-by-module gaps are in the
[feature plan](FEATURES.md#what-each-module-has-and-what-it-lacks). Record rows
below that say "Later" predate the first version of M02 to M20: private file
storage and certificate PDFs now exist, while malware scanning does not. List
screens use server-rendered tables; TanStack Table, the command palette and a
chart library are not used. Cursor pagination applies to the larger lists.

Status values: **Aligned**, **Partial**, **Later** (arrives with a module).

### Repository and backend

| Blueprint item                                                         | Current repository                                                                                | Status  |
| ---------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- | ------- |
| Turborepo, pnpm workspaces, uv bridge, pinned versions, both lockfiles | In place                                                                                          | Aligned |
| FastAPI modular monolith, async SQLAlchemy 2, Alembic                  | In place                                                                                          | Aligned |
| `api/app/` package                                                     | `apps/api/app/` (ADR 0001)                                                                        | Aligned |
| `core/`, `infrastructure/`, `shared/`, `modules/`                      | In place                                                                                          | Aligned |
| Router, schemas, service, repository, models, policies                 | In every module that needs them; see [backend code rules](#backend-code-rules). Enforced by tests | Aligned |
| Cross-module calls only through public interfaces                      | Enforced by `tests/test_architecture.py`                                                          | Aligned |
| Central authorization policy                                           | Permissions in `authentication/policies.py`; record scopes come with later modules                | Aligned |
| Durable PostgreSQL job for email                                       | Encrypted outbox and worker with retries                                                          | Aligned |
| Structured logs, request IDs, health checks                            | In place                                                                                          | Aligned |
| Private file storage and scanning                                      | M14                                                                                               | Later   |
| PDF, spreadsheet and image packages                                    | M17, M18, M02                                                                                     | Later   |

### Frontend and packages

| Blueprint item                                                                                            | Current repository                                                                                                 | Status  |
| --------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ | ------- |
| Apps `auth`, `portal`, `admin`                                                                            | In place; the optional `docs` app is not planned yet                                                               | Aligned |
| `app/` and `modules/` with public entry points (ADR 0004)                                                 | In place; deep imports are reported by lint                                                                        | Aligned |
| `ui`, `design-tokens`, `api-client`, `auth`, `validation`, `types`, `utils`, `test-utils`, shared configs | In place                                                                                                           | Aligned |
| Generated API client with drift check                                                                     | `openapi-typescript`, `openapi-fetch`, `pnpm contract:check`                                                       | Aligned |
| shadcn/ui and Radix                                                                                       | Components follow the shadcn pattern and were written by hand, not by its CLI; Radix is used for dialogs and slots | Partial |
| TanStack Query                                                                                            | Used for admin data. Sign-in forms call the client directly                                                        | Aligned |
| TanStack Table, command palette, charts, file packages                                                    | M05, M18, M19, M14                                                                                                 | Later   |
| `next-themes`                                                                                             | Not installed while only the light theme exists                                                                    | Later   |
| Vitest, Testing Library, Playwright                                                                       | In place                                                                                                           | Aligned |

`typescript` 5 is installed only in `api-client`, because the generator needs the
TypeScript JavaScript API. Everything else uses TypeScript 7.

### Design system

| Blueprint item                                              | Current repository                                   | Status  |
| ----------------------------------------------------------- | ---------------------------------------------------- | ------- |
| Brand and semantic tokens                                   | `packages/design-tokens`; indigo for primary actions | Aligned |
| Geist or Inter                                              | Inter                                                | Aligned |
| Light theme first                                           | Light only; dark mode is a later option              | Aligned |
| Glass only on sign-in panels, navigation and selected cards | Followed                                             | Aligned |
| Sidebar, top bar, role-aware navigation                     | In place; unbuilt modules show as "Planned"          | Aligned |
| Student ID search                                           | Disabled placeholder until the student modules       | Later   |
| WCAG AA review of the finished screens                      | No formal audit yet                                  | Partial |

### Quality gates

| Gate                                                                                      | Status                                |
| ----------------------------------------------------------------------------------------- | ------------------------------------- |
| CI: frozen installs, format, lint, types, contract drift, tests, audit, build, Playwright | Written; it has not yet run on GitHub |
| Migration upgrade and downgrade on a disposable database                                  | In the test suite                     |
| Backup and restore procedure                                                              | Needed before real data               |

## Backend code rules

Each module in `apps/api/app/modules/` uses these files. A module has only the
ones it needs.

| File            | Responsibility                                                                                              |
| --------------- | ----------------------------------------------------------------------------------------------------------- |
| `router.py`     | HTTP only: parameters, status codes, response headers. Calls one use case                                   |
| `schemas.py`    | Request and response models                                                                                 |
| `service.py`    | Use cases: permissions, rules, audit entries and the transaction                                            |
| `repository.py` | Every query. No permissions and no commits                                                                  |
| `models.py`     | Database tables                                                                                             |
| `public.py`     | The only interface for other modules (the `audit` package exports its own). `dependencies.py` serves routes |

- A larger module may split a use case into a file named for its job, such as
  `research/policy.py` (record-level access) or `workflow/engine.py`.
- All checks for project records come from the `research` module. Their lists
  and history entries use `research.record_page` and `research.record_change`.
- `tests/test_architecture.py` fails when a query appears outside a repository,
  when a router touches models, repositories, transactions or the audit log,
  when an API schema is defined in a router or service, when a module reaches
  into another module, or when two API schemas share a name.
- The demo seed in `app/seed/` is a development tool outside these layers.

## Frontend code rules

- One job per component and per file. Route files only load data and compose.
- A feature lives in `modules/<feature>/` and is used through its `index.ts`.
- Code used by two apps moves to a package: `ui` (components and the data
  table), `web-kit` (Next.js helpers), `api-client`, `validation`, `types`.
- Pages of one app change through the Next.js router, without a reload. Moving to
  another app is a full load, as Multi-Zones requires.
- Lists use the shared `DataTable`: search, column filters, sorting, column
  choice, paging and CSV export. It works in the browser on all loaded rows;
  move this to the API before lists reach thousands of rows.

## Rules that extend the blueprints

These add detail without changing the blueprints.

### Workflow transitions

1. Only the workflow module changes a stage status.
2. Each transition checks permission, documents, prerequisites and decision rule.
3. The status change and its history event commit in one transaction.
4. A row version stops simultaneous decisions from overwriting each other.
5. A decision refers to the exact document version reviewed and keeps a snapshot
   of the committee at that moment.
6. When staff record a meeting decision, "who decided" and "who entered it" are
   stored separately.
7. A running case stays on its template version.
8. Nobody decides on research they currently supervise or co-supervise,
   including administrators. The same applies to marking its thesis as passed.
9. A rejected stage does not move by itself. Departmental staff who do not
   supervise the research may reopen it with a reason, or discontinue the
   project. **Confirm the university's rule.**

### Records

- `audit_logs` is append-only, enforced by a database trigger.
- A revision is a new version. Finalized records are corrected, not overwritten.
- Imported records keep their source and start unverified. Missing facts show as
  "No record". No certificate is issued from an unverified record.
- A certificate gets a unique serial number, a verification code and a snapshot of
  its data. A wrong one is revoked and reissued.

### API conventions

- Prefix `/api/v1`; plural nouns; cursor pagination for lists.
- Errors use `{"error": {"code", "message", "details": []}}` and never repeat
  submitted values.
- Responses carry `X-Request-Id`.
- State-changing requests must carry the portal's `Origin`.
- Interactive documentation is at `/api/docs` outside production.

## Open conflicts and confirmations

- **Administrator approval:** the functional document says "where required"; the
  technical flow always includes it. Until the university decides, build it as a
  required step, which satisfies both.
- Confirm the university items listed in
  [functional section 12](University_Research_Portal_Architecture.md#12-decisions-requiring-university-confirmation)
  and
  [technical section 13](University_Research_Technical_Architecture.md#13-decisions-to-confirm-before-coding).
