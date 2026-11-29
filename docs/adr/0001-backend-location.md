# ADR 0001: The backend lives in `apps/api`

**Status:** Accepted

## Context

The technical blueprint shows a root `api/` folder with an `app/` package, and
notes that the repository had not been inspected. The project owner created
`apps/api` and asked for the backend to be built there.

## Decision

Keep the backend in `apps/api`. Inside it, follow the blueprint layout: `app/`,
`tests/`, `migrations/`, `pyproject.toml`, `uv.lock` and a `package.json` bridge.

## Consequences

- The `apps/*` workspace pattern already covers it.
- Where the blueprint says `api/`, read `apps/api/`.
