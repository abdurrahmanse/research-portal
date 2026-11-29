"use client";

import { AccountLink } from "@repo/auth/account-link";
import { SignOutButton } from "@repo/auth/sign-out-button";
import type { User } from "@repo/types";
import { AppShell } from "@repo/ui/app-shell";
import { renderNavLink } from "@repo/web-kit/nav-link";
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
      renderLink={renderNavLink}
      topBar={
        <>
          <AccountLink name={user.name} detail="Account settings" />
          <SignOutButton />
        </>
      }
    >
      {children}
    </AppShell>
  );
}
