// Removes the Next.js caches of every app. Stop the dev servers first.
import { readdirSync, rmSync } from "node:fs";

for (const app of readdirSync("apps")) {
  rmSync(`apps/${app}/.next`, { recursive: true, force: true });
}
console.log("Next.js caches removed.");
