// Gives a web app the public addresses from the root .env file, and nothing else,
// so database credentials and secrets never enter a Next.js process.
import { existsSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import process from "node:process";
import { parseEnv } from "node:util";

const WEB_KEYS = ["APP_URL", "API_URL", "AUTH_APP_URL", "ADMIN_APP_URL"];
const file = fileURLToPath(new URL("../.env", import.meta.url));

if (existsSync(file)) {
  const values = parseEnv(readFileSync(file, "utf8"));
  for (const key of WEB_KEYS) {
    // Real environment variables win, as in production and the tests.
    if (values[key]) process.env[key] ??= values[key];
  }
}
