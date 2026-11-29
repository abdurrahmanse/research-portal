import { defineConfig, devices } from "@playwright/test";
import { API_ENV, APP_URL, PORTS, WEB_ENV } from "./e2e/env";

const next = (app: keyof typeof PORTS, path: string) => ({
  command: `pnpm --filter ${app} exec next start --port ${PORTS[app]}`,
  url: `http://localhost:${PORTS[app]}${path}`,
  env: WEB_ENV,
  reuseExistingServer: false,
});

// Run through `pnpm test:e2e`, which prepares the database and builds the apps.
export default defineConfig({
  testDir: "./e2e",
  timeout: 90_000,
  workers: 1,
  retries: 0,
  reporter: "list",
  use: { baseURL: APP_URL, trace: "retain-on-failure" },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: [
    {
      command: `uv run --directory apps/api uvicorn app.main:app --port ${PORTS.api} --no-proxy-headers`,
      url: `http://127.0.0.1:${PORTS.api}/api/v1/health/ready`,
      env: API_ENV,
      reuseExistingServer: false,
    },
    {
      command: "uv run --directory apps/api python -m app.worker",
      wait: { stdout: /email_worker_started/ },
      env: API_ENV,
    },
    next("auth", "/auth/login"),
    // The admin app redirects anonymous visitors, so wait for a static asset.
    next("admin", "/admin/favicon.ico"),
    next("portal", "/auth/login"),
  ],
});
