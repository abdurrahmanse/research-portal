# Git and GitHub workflow

Follows [GitHub and quality gates](University_Research_Technical_Architecture.md#11-github-and-quality-gates):
one repository, one issue per feature, short-lived branches, reviewed pull
requests, a protected `main` and tagged releases. Group issues into one GitHub
milestone per [delivery milestone](University_Research_Technical_Architecture.md#10-module-ownership-and-delivery-order).

## One feature

```sh
git switch main
git pull
git switch -c feature/m04-administration
# work, in small commits
pnpm format:check && pnpm lint && pnpm check-types && pnpm test && pnpm build
git push -u origin feature/m04-administration
gh pr create
```

After CI passes and the review is done, squash and merge, then delete the branch.

The M01 branch is named `feature/f01-authentication`. It was created before the
M numbering was adopted.

## Names

| Kind        | Example                       |
| ----------- | ----------------------------- |
| Feature     | `feature/m05-student-profile` |
| Bug fix     | `fix/login-code-resend`       |
| Maintenance | `chore/update-dependencies`   |
| Refactor    | `refactor/backend-layers`     |

Commits follow [Conventional Commits](https://www.conventionalcommits.org/), for
example `feat(authentication): add administrator approval`.

## Releases

After a module is accepted, tag `main`:
`git tag v0.1.0 && git push origin v0.1.0`.

## Decisions

Record architecture decisions in `docs/adr/` as numbered files with context,
decision and consequences. To change an accepted decision, add a new record that
replaces it.

## Quality gates

`.github/workflows/ci.yml` runs frozen pnpm and uv installs, format, lint, type
check, API contract drift, backend and frontend tests (including migration
upgrade and downgrade), dependency audits, the build and the Playwright journeys.
It uses temporary PostgreSQL and Redis containers on the CI runner; local
development does not use Docker.

## Rules

- Never commit `.env`, keys, uploaded files or real student data.
- Never run destructive tests against real data.
- Never edit a merged migration. Add a new one.
- Back up existing data before migrating a database that holds it.

## Recommended GitHub settings

Protect `main`: require a pull request and passing CI, and block force pushes.
Enable secret scanning and Dependabot alerts.
