"use client";

import { SignOutButton } from "@repo/auth/sign-out-button";
import type { User } from "@repo/types";
import { AppShell } from "@repo/ui/app-shell";
import { usePathname } from "next/navigation";
import { adminNavigation } from "../navigation";
import type { ReactNode } from "react";

export function AdminShell({
  user,
  children,
}: {
  user: User;
  children: ReactNode;
}) {
  // `usePathname` excludes the /admin base path.
  const path = usePathname();
  return (
    <AppShell
      title="Administration"
      items={adminNavigation(user, path)}
      topBar={
        <>
          <p className="text-sm font-semibold">{user.name}</p>
          <SignOutButton />
        </>
      }
    >
      {children}
    </AppShell>
  );
}
