import { nextJsConfig } from "@repo/eslint-config/next-js";
import { moduleBoundaries } from "@repo/eslint-config/boundaries";

/** @type {import("eslint").Linter.Config[]} */
export default [...nextJsConfig, moduleBoundaries];
