import type { NavItem } from "@repo/ui/app-shell";
import type { User } from "@repo/types";

// Order follows functional section 9. An entry gains `href` when its module ships.
const WORKSPACE = [
  "Students",
  "Research Projects",
  "Supervision",
  "Proposals",
  "Committees",
  "Reviews",
  "Presentations",
  "Progress",
  "Thesis",
  "Publications",
  "Documents & Certificates",
  "Archive",
  "Reports",
];

export function navigationFor(user: User): NavItem[] {
  const items: NavItem[] = [
    { label: "Overview", href: "/", current: true },
    ...WORKSPACE.map((label) => ({ label })),
  ];
  // Hiding the link is a convenience: the API enforces the permission.
  if (user.permissions.includes("accounts:view")) {
    items.push({ label: "Administration", href: "/admin" });
  }
  return items;
}
