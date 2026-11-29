import type { Permission, User } from "@repo/types";
import type { NavItem } from "@repo/ui/app-shell";

const PAGES: [string, string, Permission][] = [
  ["Accounts", "/", "accounts:view"],
  ["Invitations", "/invitations", "invitations:manage"],
  ["Academic structure", "/academic", "structure:manage"],
  ["Faculty", "/faculty", "faculty:manage"],
  ["Audit log", "/audit", "audit:view"],
  ["Email delivery", "/email", "accounts:view"],
];

/** `path` excludes the /admin base path. */
export function adminNavigation(user: User, path: string): NavItem[] {
  return [
    ...PAGES.filter(([, , needed]) => user.permissions.includes(needed)).map(
      ([label, slug]) => ({
        label,
        // Relative to the /admin base path, which the router adds.
        href: slug,
        current: path === slug,
      }),
    ),
    { label: "Policies & settings" },
    { label: "Back to workspace", href: "/", external: true },
  ];
}
