"use client";

import { AccountLink } from "@repo/auth/account-link";
import { SignOutButton } from "@repo/auth/sign-out-button";
import { ROLE_LABELS, type User } from "@repo/types";
import { AppShell } from "@repo/ui/app-shell";
import { renderNavLink } from "@repo/web-kit/nav-link";
import { SearchForm } from "@repo/web-kit/search-form";
import { Search } from "lucide-react";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { navigationFor } from "../navigation";

export function WorkspaceShell({
  user,
  children,
}: {
  user: User;
  children: ReactNode;
}) {
  const path = usePathname();
  return (
    <AppShell
      title="Research Portal"
      items={navigationFor(user, path)}
      renderLink={renderNavLink}
      topBar={
        <>
          <SearchForm
            action="/search"
            className="flex min-w-0 flex-1 items-center gap-2 rounded-xl border border-border/50 bg-surface px-3 sm:max-w-md"
          >
            <Search aria-hidden className="size-4 text-muted" />
            <input
              name="q"
              required
              minLength={2}
              aria-label="Search by student ID, name or title"
              placeholder="Search student ID, name or title"
              className="min-h-10 w-full bg-transparent text-sm outline-none"
            />
          </SearchForm>
          <div className="flex items-center gap-3">
            <AccountLink
              name={user.name}
              detail={user.roles.map((role) => ROLE_LABELS[role]).join(", ")}
            />
            <SignOutButton />
          </div>
        </>
      }
    >
      {children}
    </AppShell>
  );
}
