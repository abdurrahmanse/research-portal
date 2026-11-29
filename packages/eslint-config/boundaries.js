/**
 * Frontend modules are used only through their public entry point.
 * Inside a module, use relative imports.
 */
export const moduleBoundaries = {
  rules: {
    "no-restricted-imports": [
      "warn",
      {
        patterns: [
          {
            group: ["@/modules/*/*"],
            message: "Import from the module's index, for example @/modules/login.",
          },
        ],
      },
    ],
  },
};
