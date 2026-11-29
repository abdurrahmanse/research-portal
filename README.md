# Research Portal

A web platform for research, built as a TypeScript monorepo with Next.js, React, Turborepo and pnpm.

![Node.js](https://img.shields.io/badge/Node.js-%3E%3D24-339933?logo=nodedotjs&logoColor=white)
![pnpm](https://img.shields.io/badge/pnpm-11.25.0-F69220?logo=pnpm&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-7-3178C6?logo=typescript&logoColor=white)

## Project Status

Research Portal is in **early development**. The monorepo, shared packages and two application shells are in place. Both applications still show the default starter page. Authentication, administration and research features are not implemented yet, and there is no backend service in the repository.

## Applications and Packages

| Path                         | Package name              | Description                                       | Local URL               |
| ---------------------------- | ------------------------- | ------------------------------------------------- | ----------------------- |
| `apps/auth`                  | `web`                     | Authentication application (Next.js)              | <http://localhost:3000> |
| `apps/admin`                 | `docs`                    | Administration application (Next.js)              | <http://localhost:3001> |
| `packages/ui`                | `@repo/ui`                | Shared React components: `Button`, `Card`, `Code` |                         |
| `packages/eslint-config`     | `@repo/eslint-config`     | Shared ESLint configurations                      |                         |
| `packages/typescript-config` | `@repo/typescript-config` | Shared TypeScript configurations                  |                         |

> **Note:** The application package names come from the starter template and do not match their folder names. Use the package name with `--filter`.

## Tech Stack

| Area             | Technology                                                                            |
| ---------------- | ------------------------------------------------------------------------------------- |
| Framework        | [Next.js 16](https://nextjs.org/) (App Router)                                        |
| UI library       | [React 19](https://react.dev/)                                                        |
| Language         | [TypeScript 7](https://www.typescriptlang.org/)                                       |
| Monorepo tooling | [Turborepo](https://turborepo.dev/) and [pnpm workspaces](https://pnpm.io/workspaces) |
| Code quality     | [ESLint](https://eslint.org/) and [Prettier](https://prettier.io/)                    |

## Getting Started

### Prerequisites

- [Node.js](https://nodejs.org/) 24 or later
- [pnpm](https://pnpm.io/installation) 11.25.0, the version set in `package.json`

### Installation

```sh
git clone https://github.com/abdurrahmanse/research-portal.git
cd research-portal
pnpm install
```

### Development

Start both applications:

```sh
pnpm dev
```

To start one application:

```sh
pnpm exec turbo dev --filter=web    # apps/auth
pnpm exec turbo dev --filter=docs   # apps/admin
```

## Scripts

Run these from the repository root.

| Command            | Description                                        |
| ------------------ | -------------------------------------------------- |
| `pnpm dev`         | Start the development servers                      |
| `pnpm build`       | Create production builds of the applications       |
| `pnpm lint`        | Lint the applications and the UI package           |
| `pnpm check-types` | Run TypeScript type checks                         |
| `pnpm format`      | Format TypeScript and Markdown files with Prettier |

To run a production build of one application:

```sh
pnpm build
pnpm --filter web start    # use "docs" for apps/admin
```

Both `start` scripts use port 3000 by default. To run both at once, give one a different port with the `PORT` environment variable.

## Project Structure

```text
research-portal/
├── apps/
│   ├── admin/                # Administration application
│   └── auth/                 # Authentication application
├── packages/
│   ├── eslint-config/        # Shared ESLint rules
│   ├── typescript-config/    # Shared TypeScript settings
│   └── ui/                   # Shared React components
├── package.json              # Root scripts and tooling
├── pnpm-workspace.yaml       # Workspace definition
└── turbo.json                # Turborepo task pipeline
```

## Using Shared Components

Applications that depend on `@repo/ui` import each component from its own path:

```tsx
import { Button } from "@repo/ui/button";
```

## Contributing

1. Create a branch from `main`.
2. Make your changes.
3. Check them with `pnpm lint`, `pnpm check-types` and `pnpm build`.
4. Open a pull request that explains what changed and why.

## Author

Maintained by [Abdur Rahman](https://github.com/abdurrahmanse).
