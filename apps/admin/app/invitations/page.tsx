import { requirePermission } from "@repo/auth/server";
import type { Metadata } from "next";
import { InvitationsPanel } from "@/modules/invitations";

export const metadata: Metadata = { title: "Invitations" };

export default async function InvitationsPage() {
  await requirePermission("invitations:manage");
  return <InvitationsPanel />;
}
