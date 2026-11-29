// Creates apps/api/.env.local with a random secret. Never overwrites it.
import { randomBytes } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";

const target = "apps/api/.env.local";

if (existsSync(target)) {
  console.log(`Nothing changed: ${target} already exists.`);
} else {
  const content = readFileSync("apps/api/.env.example", "utf8").replace(
    /^SECRET_KEY=$/m,
    `SECRET_KEY=${randomBytes(32).toString("base64")}`,
  );
  writeFileSync(target, content, { mode: 0o600 });
  console.log(`Created ${target}`);
}
