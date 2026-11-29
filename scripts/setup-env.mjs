// Creates the root .env with a random secret. Never overwrites it.
import { randomBytes } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";

if (existsSync(".env")) {
  console.log("Nothing changed: .env already exists.");
} else {
  const content = readFileSync(".env.example", "utf8").replace(
    /^SECRET_KEY=$/m,
    `SECRET_KEY=${randomBytes(32).toString("base64")}`,
  );
  writeFileSync(".env", content, { mode: 0o600 });
  console.log("Created .env");
}
