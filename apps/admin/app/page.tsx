import { requireUser } from "@repo/auth/server";
import { redirect } from "next/navigation";
import type { Metadata } from "next";
import { AccountsPanel } from "@/modules/accounts";

export const metadata: Metadata = { title: "Accounts" };

export default async function AccountsPage() {
  const user = await requireUser();
  // Others with administration rights start at a page they may open. These
  // paths stay inside the /admin base path.
  if (!user.permissions.includes("accounts:view")) {
    redirect(
      user.permissions.includes("structure:manage") ? "/academic" : "/audit",
    );
  }
  return <AccountsPanel currentUserId={user.id} />;
}
