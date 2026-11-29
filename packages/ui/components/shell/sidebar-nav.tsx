import { cn } from "@repo/utils";
import type { LinkRenderer, NavItem } from "./types";

export function SidebarNav({
  items,
  renderLink,
}: {
  items: NavItem[];
  renderLink: LinkRenderer;
}) {
  return (
    <nav aria-label="Main">
      <ul className="grid gap-1">
        {items.map((item) => (
          <li key={item.label}>
            {item.href ? (
              renderLink({
                href: item.href,
                external: item.external,
                "aria-current": item.current ? "page" : undefined,
                className: cn(
                  "block rounded-lg px-3 py-2 text-sm font-medium text-white hover:bg-white/10",
                  item.current && "bg-white/15",
                ),
                children: item.label,
              })
            ) : (
              <span className="flex items-center justify-between gap-2 px-3 py-2 text-sm text-white/60">
                {item.label}
                <span className="rounded border border-white/30 px-1.5 text-[0.65rem]">
                  Planned
                </span>
              </span>
            )}
          </li>
        ))}
      </ul>
    </nav>
  );
}
