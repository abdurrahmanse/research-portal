"use client";

import { SignOutButton } from "@repo/auth/sign-out-button";
import type { User } from "@repo/types";
import { AppShell } from "@repo/ui/app-shell";
import { usePathname } from "next/navigation";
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
      items={[
        { label: "Accounts", href: "/admin", current: path === "/" },
        {
          label: "Invitations",
          href: "/admin/invitations",
          current: path === "/invitations",
        },
        {
          label: "Academic structure",
          href: "/admin/academic",
          current: path === "/academic",
        },
        {
          label: "Faculty",
          href: "/admin/faculty",
          current: path === "/faculty",
        },
        {
          label: "Audit log",
          href: "/admin/audit",
          current: path === "/audit",
        },
        { label: "Policies & settings" },
        { label: "Back to workspace", href: "/" },
      ]}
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
