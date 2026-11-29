import type { NavItem } from "@repo/ui/app-shell";
import type { User } from "@repo/types";

// Order follows functional section 9.
const WORKSPACE: [string, string][] = [
  ["Overview", "/"],
  ["Students", "/students"],
  ["Research Projects", "/projects"],
  ["Supervision", "/supervision"],
  ["Proposals", "/proposals"],
  ["Committees", "/committees"],
  ["Reviews", "/reviews"],
  ["Presentations", "/presentations"],
  ["Progress", "/progress"],
  ["Thesis", "/thesis"],
  ["Publications", "/publications"],
  ["Documents & Certificates", "/documents"],
  ["Archive", "/archive"],
  ["Reports", "/reports"],
];

export function navigationFor(user: User, path: string): NavItem[] {
  const items: NavItem[] = WORKSPACE.map(([label, href]) => ({
    label,
    href,
    current: href === "/" ? path === "/" : path.startsWith(href),
  }));
  // Hiding the link is a convenience: the API enforces the permission.
  if (user.permissions.includes("accounts:view")) {
    items.push({ label: "Administration", href: "/admin" });
  }
  return items;
}
