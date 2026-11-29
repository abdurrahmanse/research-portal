# Research Portal

A system for **university teachers** to manage student research: supervision,
proposals, committee approvals, thesis records, certificates and publications.
Students do not sign in; their research history is kept as records.

> **Status:** development build with demo data. All modules M01 to M20 have a
> first working version; several are partial. See the
> [feature plan](docs/FEATURES.md) for what each one still lacks.

## Documentation

The first two are the sources of truth.

- [Functional architecture](docs/University_Research_Portal_Architecture.md)
- [Technical blueprint](docs/University_Research_Technical_Architecture.md)
- [Architecture overview and alignment](docs/ARCHITECTURE.md)
- [Feature plan](docs/FEATURES.md)
- [Git and GitHub workflow](docs/GIT_WORKFLOW.md)
- [M01 Authentication](docs/modules/M01-authentication.md)
- [Decision records](docs/adr)

## Structure

| Path                                                      | Contents                                      |
| --------------------------------------------------------- | --------------------------------------------- |
| `apps/api`                                                | FastAPI modular monolith and the email worker |
| `apps/auth`                                               | Sign-in, registration and recovery (Next.js)  |
| `apps/portal`                                             | Teacher workspace and gateway (Next.js)       |
| `apps/admin`                                              | Account approval and invitations (Next.js)    |
| `packages/api-client`                                     | Client generated from the OpenAPI contract    |
| `packages/auth`                                           | Session-aware UI helpers                      |
| `packages/ui`, `packages/design-tokens`                   | Components and theme                          |
| `packages/validation`, `packages/types`, `packages/utils` | Shared frontend code                          |
| `packages/test-utils`                                     | Shared test helpers                           |
| `packages/eslint-config`, `packages/typescript-config`    | Shared configuration                          |
| `e2e`                                                     | End-to-end journeys                           |

## Run locally

Requirements: Node.js 24+, pnpm, [uv](https://docs.astral.sh/uv/), and local
PostgreSQL and Redis servers. Docker is not needed.

```sh
pnpm install
uv sync --directory apps/api
createdb research_portal
pnpm setup:env          # creates the root .env with a new secret
pnpm db:migrate
pnpm dev                # three web apps, the API and the email worker
```

Open <http://localhost:3001>. Use this address, not the individual app ports.

### Demo data

```sh
pnpm db:seed                 # an empty research database
pnpm db:seed --reset         # replace earlier demo data
```

It creates invented departments, teachers, students and about eight years of
research, including legacy and running projects, and prints the demo sign-in
accounts with a new password. Set `DEMO_PASSWORD` to choose it. Seeding refuses
to run in production or against a remote database. `--reset` removes **all**
research records, but never non-demo sign-in accounts or the audit log.

With the `console` email driver, sign-in codes appear in the worker output and in
`var/dev-mail.log`. Uploaded and demo files are stored in `var/storage`.

### A page shows 404 or "Module not found"

A development server that stayed running while packages or pages were added can
keep a stale route list. Stop it and run `pnpm dev:clean`, which removes the
Next.js caches and starts again.

### The first administrator

```sh
pnpm teacher invite you@university.edu SUPER_ADMIN
```

Register at <http://localhost:3001/auth/register>, then approve yourself:

```sh
pnpm teacher approve you@university.edu
```

Afterwards, invite and approve everyone else at <http://localhost:3001/admin>.

With the default `console` email driver, codes appear in the `dev:worker` output
of `pnpm dev`. To send real email, follow the
[Brevo setup](docs/modules/M01-authentication.md#brevo-setup).

If your PostgreSQL needs a user or password, edit `DATABASE_URL` in
the root `.env`. API docs: <http://localhost:3001/api/docs>.

### Environment

All configuration lives in one file, `.env`, at the repository root. Git ignores
it; [`.env.example`](.env.example) documents every setting. The web apps receive
only the application addresses from it.

## Checks

```sh
pnpm verify            # format, lint, types, tests and build
pnpm test:e2e          # end-to-end journeys on separate ports and database
pnpm contract:generate # after any API change, then commit the result
pnpm audit:deps
```

Tests need PostgreSQL and Redis. They recreate `research_portal_test` and
`research_portal_e2e` and use Redis databases 15 and 14. The first end-to-end
run needs `pnpm exec playwright install chromium`.

## Author

**Abdur Rahman** ([@abdurrahmanse](https://github.com/abdurrahmanse))
