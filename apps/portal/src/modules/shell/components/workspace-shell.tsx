"use client";

import { SignOutButton } from "@repo/auth/sign-out-button";
import { ROLE_LABELS, type User } from "@repo/types";
import { AppShell } from "@repo/ui/app-shell";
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
      topBar={
        <>
          <form
            action="/search"
            role="search"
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
          </form>
          <div className="flex items-center gap-3">
            <p className="text-right text-sm leading-tight">
              <span className="block font-semibold">{user.name}</span>
              <span className="text-muted">
                {user.roles.map((role) => ROLE_LABELS[role]).join(", ")}
              </span>
            </p>
            <SignOutButton />
          </div>
        </>
      }
    >
      {children}
    </AppShell>
  );
}
