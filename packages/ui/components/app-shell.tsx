import { cn } from "@repo/utils";
import type { ReactNode } from "react";

export interface NavItem {
  label: string;
  /** Omitted while the module is not built yet. */
  href?: string;
  current?: boolean;
}

function Navigation({ items }: { items: NavItem[] }) {
  return (
    <nav aria-label="Main">
      <ul className="grid gap-1">
        {items.map((item) => (
          <li key={item.label}>
            {item.href ? (
              // A plain link: some targets live in another Next.js zone.
              <a
                href={item.href}
                aria-current={item.current ? "page" : undefined}
                className={cn(
                  "block rounded-lg px-3 py-2 text-sm font-medium text-white hover:bg-white/10",
                  item.current && "bg-white/15",
                )}
              >
                {item.label}
              </a>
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

/** Sidebar, top bar and content. Navigation collapses on small screens. */
export function AppShell({
  title,
  items,
  topBar,
  children,
}: {
  title: string;
  items: NavItem[];
  topBar: ReactNode;
  children: ReactNode;
}) {
  return (
    <div className="min-h-dvh md:grid md:grid-cols-[16rem_1fr]">
      <aside className="bg-navigation p-4 md:sticky md:top-0 md:h-dvh md:overflow-y-auto">
        <p className="px-3 pb-4 text-lg font-bold text-white">
          {title}
          <span className="mt-1 block h-0.5 w-10 bg-accent" />
        </p>
        <div className="hidden md:block">
          <Navigation items={items} />
        </div>
        <details className="md:hidden">
          <summary className="cursor-pointer px-3 py-2 text-sm font-semibold text-white">
            Menu
          </summary>
          <Navigation items={items} />
        </details>
      </aside>
      <div className="min-w-0">
        <header className="glass sticky top-0 z-10 flex flex-wrap items-center justify-between gap-3 px-5 py-3">
          {topBar}
        </header>
        <main className="p-4 sm:p-6">{children}</main>
      </div>
    </div>
  );
}
