import { requirePermission } from "@repo/auth/server";
import type { Metadata } from "next";
import { AccountsPanel } from "@/modules/accounts";

export const metadata: Metadata = { title: "Accounts" };

export default async function AccountsPage() {
  const user = await requirePermission("accounts:view");
  return <AccountsPanel currentUserId={user.id} />;
}
