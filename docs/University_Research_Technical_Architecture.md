# University Research Portal — Technical Architecture & Development Blueprint

> Companion to the functional architecture. Proposed implementation baseline, not an installed or tested system. Existing repository and local PostgreSQL configuration have not been inspected. Package versions must be resolved and tested against the actual repository before installation.

## 1. Architectural decisions

- Turborepo + pnpm workspaces; TypeScript, Next.js App Router, React and Tailwind CSS.
- One FastAPI modular monolith in the existing root `api/` directory; Python dependencies managed with uv.
- Local PostgreSQL is the authoritative relational database; SQLAlchemy 2 and Alembic manage persistence and migrations.
- Separate deployable frontend apps: auth, portal, admin; optional docs app. Faculty, supervisors and committees use role-specific portal workspaces. Students are records, never login users.
- Shared design system, API contracts and configuration; no microservices, Kubernetes or separate database per module initially.
- REST/OpenAPI is the contract boundary. FastAPI owns authorization, workflow decisions and persistence. Next.js owns presentation and optional same-origin request proxying.

```mermaid
flowchart TD
  A[Auth app] --> P[Shared frontend packages]
  B[Portal app] --> P
  C[Admin app] --> P
  P --> G[Same-origin gateway / proxy]
  G --> F[FastAPI modular monolith]
  F --> D[(Local PostgreSQL)]
  F --> S[Private file storage]
  F --> E[Brevo email]
```

## 2. Monorepo layout

```text
research-platform/
  apps/
    auth/                 # login, restricted registration, OTP, recovery
    portal/               # faculty, supervisor, committee workspaces
    admin/                # user, academic and workflow administration
    docs/                 # optional developer documentation
  packages/
    ui/                   # shadcn/ui components and shared patterns
    design-tokens/        # Tailwind theme, CSS variables, typography
    api-client/           # generated OpenAPI types and client
    auth/                 # session-aware UI helpers, not security authority
    validation/           # reusable frontend schemas
    types/                # shared UI/domain-facing types
    utils/                # pure shared utilities
    eslint-config/
    typescript-config/
    test-utils/
  api/                    # existing backend directory
    app/
    tests/
    migrations/
    pyproject.toml
    uv.lock
    package.json          # optional Turbo task bridge, no JS backend
  docs/
    architecture/
    adr/
    modules/
  .github/workflows/
  pnpm-workspace.yaml
  pnpm-lock.yaml
  turbo.json
  package.json
  .env.example
```

### Turborepo operating model

- Declare apps/*, packages/* and optionally api as pnpm workspace members. The API bridge exposes scripts invoking `uv run` from api; Python dependencies remain in uv.lock.
- Define build, lint, typecheck, test, dev and contract-generation tasks. Build depends on upstream builds (`^build`); development tasks are persistent and uncached. Configure actual build outputs, including `.next/**` excluding `.next/cache/**`.
- Use package dependency declarations (`workspace:*`) rather than relative imports across apps. Use `turbo run dev --filter=...` for individual apps, and filtered tasks for affected packages in CI.
- Declare relevant environment variables and lockfiles as task inputs. Never cache secrets, uploaded files, database contents or migration execution. Remote cache is optional, with access controls.
- Generate API contracts from a deterministic OpenAPI snapshot; check drift in CI. Do not require a running production API to build frontend packages.
- Pin Node, pnpm and Python versions; commit both lockfiles. Use frozen installs in CI. Do not copy all dependencies into every app.
- Turborepo orchestrates tasks and caching, not application routing, authentication or Python dependency resolution.

## 3. Frontend modular monolith structure (per app)

```text
apps/portal/src/
  app/                    # thin Next.js routes and layouts
    (workspace)/
      students/
      research/
      committees/
      approvals/
      documents/
  modules/
    students/
      components/
      hooks/
      services/
      schemas/
      types/
      index.ts
    supervisors/
    research/
    workflow/
    proposals/
    committees/
    reviews/
    presentations/
    progress/
    documents/
    thesis/
    publications/
    certificates/
    archive/
    dashboard/
  components/             # app-specific shared composition
  lib/                    # app integration helpers
```

Auth and admin follow the same route/module separation with their own domains. Keep server components as default; use client components for interactive forms, tables and charts. Use TanStack Query for client server-state, local React state for local UI and Zustand only for genuinely shared client state. Do not duplicate server state in global stores. Module public entry points prevent deep cross-module imports. Shared packages must not import application code.

## 4. Backend modular monolith

```text
api/app/
  main.py
  core/                   # settings, security, errors, logging
  infrastructure/         # PostgreSQL, storage, email adapters
  modules/
    authentication/
      router.py
      schemas.py
      service.py
      repository.py
      models.py
      policies.py
    faculty/
    academic_structure/
    administration/
    students/
    supervisors/
    research/
    workflow/
    proposals/
    committees/
    reviews/
    presentations/
    progress/
    documents/
    thesis/
    publications/
    certificates/
    archive/
    dashboard/
    audit/
  shared/                 # narrowly scoped common primitives
```

Routers handle HTTP; services own use cases; repositories handle persistence; policies enforce permissions. Start with only files each module actually needs. Cross-module operations call public service interfaces, not another module's repository directly. Keep related workflow updates and audit records in a transaction. Use one consistent SQLAlchemy session strategy (async recommended with asyncpg); avoid blocking I/O in async handlers. Background email and document jobs can begin with a durable PostgreSQL-backed job/outbox worker; introduce Redis only if justified. Do not rely on in-process background tasks for guaranteed delivery.

## 5. Frontend package catalogue (40 candidates)

Install by feature, not all at once. Shared tooling belongs at root or in its owning package. shadcn/ui generates component source; its Radix dependencies vary by selected component and are not a single runtime library.

| # | Package | Purpose | Adoption |
|---|---|---|---|
|1|next|App Router|Foundation|
|2|react|UI runtime|Foundation|
|3|react-dom|DOM renderer|Foundation|
|4|typescript|Type safety|Foundation|
|5|tailwindcss|Styling|Foundation|
|6|@tailwindcss/postcss|Tailwind v4 PostCSS integration|Foundation if v4|
|7|postcss|CSS pipeline|Foundation|
|8|shadcn|Component generation CLI|Foundation|
|9|@radix-ui/react-dialog|Accessible dialogs|As needed|
|10|@radix-ui/react-dropdown-menu|Menus|As needed|
|11|@radix-ui/react-select|Selects|As needed|
|12|@radix-ui/react-tabs|Profile tabs|As needed|
|13|@radix-ui/react-tooltip|Tooltips|As needed|
|14|@radix-ui/react-popover|Popovers|As needed|
|15|class-variance-authority|Component variants|Foundation|
|16|clsx|Conditional classes|Foundation|
|17|tailwind-merge|Class conflict resolution|Foundation|
|18|lucide-react|Icons|Foundation|
|19|next-themes|Theme preference|Foundation|
|20|motion|Subtle animations|Optional|
|21|react-hook-form|Forms|Auth|
|22|@hookform/resolvers|Schema integration|Auth|
|23|zod|Frontend validation|Auth|
|24|@tanstack/react-query|Server state|Auth / portal|
|25|@tanstack/react-table|Research tables|Portal|
|26|@tanstack/react-virtual|Large lists|When measured|
|27|zustand|Shared UI state|Optional|
|28|openapi-typescript|API type generation|Foundation|
|29|openapi-fetch|Typed REST client|Foundation|
|30|date-fns|Date formatting|Portal|
|31|react-day-picker|Scheduling UI|Portal|
|32|sonner|Notifications|Foundation|
|33|cmdk|Global search UI|Portal|
|34|recharts|Analytics charts|Dashboard|
|35|react-dropzone|File selection|Documents|
|36|react-pdf|PDF preview|Documents|
|37|vitest|Unit tests|Foundation|
|38|@testing-library/react|Component tests|Foundation|
|39|@playwright/test|End-to-end tests|Foundation|
|40|eslint|Linting|Foundation|

Additional peer/dev dependencies (e.g. React types, Next ESLint configuration, jsdom, PDF worker) are resolved as needed. Match existing Tailwind major version; do not mix v3 and v4 setup. Use one Radix import strategy consistent with generated shadcn components. Native fetch through openapi-fetch avoids redundant Axios. No duplicate UI frameworks.

## 6. Backend package catalogue (30 candidates)

| # | Package | Purpose | Adoption |
|---|---|---|---|
|1|fastapi|API framework|Foundation|
|2|uvicorn|ASGI server|Foundation|
|3|pydantic|Validation|Foundation|
|4|pydantic-settings|Environment configuration|Foundation|
|5|sqlalchemy|ORM and transactions|Foundation|
|6|asyncpg|Async PostgreSQL driver|Foundation|
|7|alembic|Migrations|Foundation|
|8|pwdlib[argon2]|Password hashing|Auth|
|9|email-validator|Email validation|Auth|
|10|httpx|Brevo REST client and HTTP testing|Auth|
|11|python-multipart|Multipart upload|Documents|
|12|cryptography|Cryptographic primitives when required|Conditional|
|13|jinja2|Email and certificate templates|Auth / certificates|
|14|tenacity|Bounded transient retries|Integrations|
|15|structlog|Structured logs|Foundation|
|16|pillow|Image validation and resizing|Profiles|
|17|filetype|File signature checks|Documents|
|18|pypdf|PDF metadata and inspection|Documents|
|19|reportlab|Certificate PDF generation|Certificates|
|20|python-docx|Editable document templates|Optional|
|21|openpyxl|Historical spreadsheet import/export|Archive|
|22|boto3|S3-compatible storage adapter|When needed|
|23|redis|Shared cache/rate-limit backend|When needed|
|24|arq|Redis-backed job queue|Optional; requires Redis|
|25|pytest|Testing|Foundation|
|26|pytest-asyncio|Async tests|Foundation|
|27|pytest-cov|Coverage|Foundation|
|28|ruff|Lint and formatting|Foundation|
|29|mypy|Static type checking|Foundation|
|30|pip-audit|Dependency vulnerability checks|CI|

Use Python standard library secrets, hashlib/hmac and datetime where appropriate. Brevo uses httpx; no duplicate email SDK required. Opaque sessions avoid JWT complexity; PyJWT is an alternative only if token architecture is deliberately adopted. Validate package compatibility and security advisories at implementation time.

## 7. Authentication across apps (M01)

Prefer a same-origin gateway routing auth, portal, admin and API paths to separate apps. Local development can use a proxy or individually configured origins. Use server-issued opaque sessions, secure HttpOnly cookies, SameSite policy, CSRF protection for state changes, session rotation and revocation. Production requires HTTPS. If subdomains are chosen later, design explicit secure SSO handoff rather than broadly sharing cookies by default. Never store long-lived session credentials in localStorage.

Invitation/verified faculty eligibility -> registration -> Brevo email OTP -> administrator approval -> role assignment -> activation. Email domain alone does not prove faculty status. OTP is short-lived, single-use, stored as keyed digest, rate limited by account and IP, with resend cooldown and attempt limits. Use generic responses to avoid account enumeration. Audit account changes without logging OTPs or passwords. FastAPI checks role, department, supervisor assignment and committee membership for every protected operation. Frontend route guards are UX only.

## 8. PostgreSQL and file architecture

Use the user's existing local PostgreSQL server; obtain connection details via environment variables, inspect existing schema before migrations, back up existing data and use a dedicated project database or schema with least-privilege credentials. No destructive reset. Use a separate test database. PostgreSQL full-text search and indexed student IDs are sufficient initially; add external search only after measurement.

Images and documents are first-class records. Recommended: PostgreSQL stores metadata, ownership, version, checksum, MIME type, storage key and access policy; actual binary files live in private local storage outside public web roots and Git. This is a deliberate alternative to putting all binary bytes in PostgreSQL. If database-resident images are mandatory, small avatars can use BYTEA with strict limits; keep large thesis/PPT/PDF files in storage. A storage interface allows future S3/MinIO migration.

```mermaid
flowchart LR
  U[Authorized faculty] --> V[Upload validation]
  V --> Q[Quarantine / scan]
  Q --> S[Private storage]
  Q --> M[(PostgreSQL metadata)]
  M --> R[Student research timeline]
  R --> A[Authorized download endpoint]
  A --> S
```

Support avatar JPEG/PNG/WebP, proposal PDF/DOCX, presentation PDF/PPTX, thesis and research papers. Validate extension, signature, size and authorization; scan files with an appropriate malware scanner before release; do not execute uploaded content. Use random storage keys, sanitized download names and controlled preview. Stream large files; serve office files as downloads unless a safe conversion pipeline is implemented. Version every revision; preserve previous approvals linked to the exact version. Download by authenticated endpoint or short-lived signed URL after permission check. Audit sensitive downloads. Coordinate file and database backups; test restoration. Handle failed uploads and orphan cleanup. Historical records may have missing documents; mark them explicitly.

## 9. Design system

Academic enterprise aesthetic: four brand colors plus neutral and semantic tokens.

| Token | Value | Use |
|---|---|---|
|Academic Navy|#142D4E|Navigation and identity|
|Research Indigo|#5146A6|Primary actions|
|Academic Teal|#087F82|Progress and highlights|
|Muted Gold|#B68A43|Restrained academic accents|
|Canvas|#F5F7FB|Background|
|Ink|#17243A|Text|

Semantic success/warning/error/info colors are separate and always accompanied by text or icons. Use CSS variables shared by all apps; Tailwind maps to semantic tokens. Use Geist or Inter with a suitable Bengali fallback if localization is required. Use consistent spacing (4px base), 8–16px radii, subtle shadows and readable typography. Glass effects on auth panels, navigation and selected cards only; opaque surfaces for tables, forms and document readers. Verify WCAG AA contrast, keyboard navigation, focus states, reduced motion and responsive layouts. Dark mode optional after light theme is validated.

Shared UI: buttons, inputs, OTP, dialogs, alerts, avatars, breadcrumbs, tables, status chips, timelines, stepper, file cards, upload progress, PDF viewer, empty/loading/error states, charts and search command palette. Use real authorized profile images, initials fallback, consistent Lucide icons and meaningful data visualizations. Avoid decorative images that distract from academic work.

Portal layout: sidebar + top bar + global student-ID search + role-aware content. Student detail: identity, supervisor, research status, chronological workflow, document versions, committee decisions, presentations, thesis, certificates and publications. Admin uses the same tokens/components but its own navigation. Auth uses restrained glass panels and clear form states.

## 10. Module ownership and delivery order

| Milestone | Modules | Main dependencies |
|---|---|---|
|1|M01 Authentication|DB, email, baseline audit and permissions|
|2|M04 Administration, M03 Academic Structure, M02 Faculty|M01|
|3|M05 Students, M06 Supervisors, M07 Research, M08 Workflow, M14 Documents|Foundation|
|4|M09 Proposals, M10 Committees, M11 Reviews, M12 Presentations|Core research and documents|
|5|M13 Progress, M15 Thesis, M16 Publications|Workflow and reviews|
|6|M17 Certificates, M18 Archive/Search|Verified research records|
|7|M19 Dashboard/Notifications, M20 Audit reporting|All domains|

Audit capture, access controls and basic notification infrastructure begin with M01, not milestone 7. Workflow stages and committee names are configurable pending institutional confirmation. Publications may run alongside thesis workflow where policy allows.

## 11. GitHub and quality gates

One issue per feature with acceptance criteria; short-lived feature branch; PR review; protected main; versioned release tags. Commit architecture decisions in docs/adr. CI: frozen pnpm/uv installs, lint, typecheck, unit/integration tests, frontend build, OpenAPI drift check, security scans and selected Playwright journeys. Test PostgreSQL migrations against disposable databases; never run destructive tests on local real data. Keep secrets out of Git and browser bundles. Use structured logs, health checks, request IDs, error boundaries, backup/restore procedures and permission-denial tests. Docker Compose optional for reproducibility, not a requirement to replace the existing PostgreSQL server.

## 12. First implementation acceptance criteria

M01 is complete only when invitation/eligibility, registration, OTP delivery and expiry, approval, login/logout, recovery, role enforcement, cross-app session behavior, revocation, rate limiting and audit tests pass. Auth UI and shared tokens must be reusable by portal/admin. No student registration. No subsequent domain feature should bypass the central authorization policy.

## 13. Decisions to confirm before coding

- Existing repository layout, installed versions, local PostgreSQL database/schema and non-destructive migration plan.
- Deployment domains and same-origin gateway configuration.
- Faculty eligibility source, institutional email rules and Brevo verified sender/API credentials (store securely, never commit).
- Whether actual image bytes must be stored in PostgreSQL or metadata plus private storage is acceptable.
- File size/retention policy, malware scanner and backup destination.
- University approval workflow, certificate authority and access rules.

This blueprint is a recommended target architecture. No packages have been installed, no existing files modified, and no database connection or compatibility test has been performed.
