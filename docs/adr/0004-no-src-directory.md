# ADR 0004: No `src` directories

**Status:** Accepted

## Context

The technical blueprint shows `src/app` and `src/modules` in each frontend app.
The project owner decided that the project does not use `src` directories.

## Decision

- Apps keep `app/` (routes), `modules/` (features) and `lib/` at their root. The
  `@/` import alias points to the app root.
- `packages/ui` keeps its components in `components/`. Other packages keep their
  files at the package root.

## Consequences

Where the blueprint says `apps/<name>/src/`, read `apps/<name>/`. Module
boundaries and public entry points do not change.
