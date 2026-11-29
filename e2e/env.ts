// Ports and stores used only by the end-to-end run, so `pnpm dev` can stay up.
import { resolve } from "node:path";

export const PORTS = { api: 8100, auth: 3100, portal: 3101, admin: 3102 };
export const APP_URL = `http://localhost:${PORTS.portal}`;
// Commands run from the repository root.
export const MAIL_FILE = resolve("e2e/.mail.jsonl");

export const API_ENV = {
  ENVIRONMENT: "test",
  DATABASE_URL:
    process.env.E2E_DATABASE_URL ??
    "postgresql+asyncpg://localhost:5432/research_portal_e2e",
  REDIS_URL: process.env.E2E_REDIS_URL ?? "redis://localhost:6379/14",
  REDIS_PREFIX: "rp-e2e",
  APP_URL,
  SECRET_KEY: "end-to-end-test-secret-not-used-anywhere-else",
  EMAIL_DRIVER: "file",
  EMAIL_FILE_PATH: MAIL_FILE,
  STORAGE_DIR: resolve("e2e/.storage"),
};

export const WEB_ENV = {
  APP_URL,
  API_URL: `http://127.0.0.1:${PORTS.api}`,
  AUTH_APP_URL: `http://localhost:${PORTS.auth}`,
  ADMIN_APP_URL: `http://localhost:${PORTS.admin}`,
};
