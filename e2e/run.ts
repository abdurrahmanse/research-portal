// Prepares data, builds the apps for the test ports, then runs Playwright.
import { execFileSync } from "node:child_process";
import { rmSync } from "node:fs";
import { API_ENV, MAIL_FILE, WEB_ENV } from "./env.ts";

const run = (command: string, args: string[], env: Record<string, string>) =>
  execFileSync(command, args, {
    stdio: "inherit",
    env: { ...process.env, ...env },
  });

rmSync(MAIL_FILE, { force: true });
run(
  "uv",
  ["run", "--directory", "apps/api", "python", "../../e2e/prepare.py"],
  API_ENV,
);
run(
  "uv",
  ["run", "--directory", "apps/api", "alembic", "upgrade", "head"],
  API_ENV,
);
// `--force`: the portal's rewrite targets are fixed at build time.
run("pnpm", ["exec", "turbo", "run", "build", "--force"], WEB_ENV);
run("pnpm", ["exec", "playwright", "test", ...process.argv.slice(2)], {});
