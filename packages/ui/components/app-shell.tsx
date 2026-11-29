import type { ReactNode } from "react";
import { SidebarNav } from "./shell/sidebar-nav";
import type { LinkRenderer, NavItem } from "./shell/types";

export type { LinkRenderer, NavItem };

const plainLink: LinkRenderer = ({ external: _external, ...props }) => (
  <a {...props} />
);

/** Sidebar, top bar and content. Navigation collapses on small screens. */
export function AppShell({
  title,
  items,
  topBar,
  children,
  renderLink = plainLink,
}: {
  title: string;
  items: NavItem[];
  topBar: ReactNode;
  children: ReactNode;
  /** The app passes its router's link, so pages change without a reload. */
  renderLink?: LinkRenderer;
}) {
  const navigation = <SidebarNav items={items} renderLink={renderLink} />;
  return (
    <div className="min-h-dvh md:grid md:grid-cols-[16rem_1fr]">
      <aside className="bg-navigation p-4 md:sticky md:top-0 md:h-dvh md:overflow-y-auto">
        <p className="px-3 pb-4 text-lg font-bold text-white">
          {title}
          <span className="mt-1 block h-0.5 w-10 bg-accent" />
        </p>
        <div className="hidden md:block">{navigation}</div>
        <details className="md:hidden">
          <summary className="cursor-pointer px-3 py-2 text-sm font-semibold text-white">
            Menu
          </summary>
          {navigation}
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
