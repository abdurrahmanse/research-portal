import { appUrl, requireUser } from "@repo/auth/server";
import { ROLE_LABELS } from "@repo/types";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";
import { AccountSettings } from "@/modules/account";

export const metadata: Metadata = { title: "Account settings" };

export default async function AccountPage() {
  const user = await requireUser();
  return (
    <main className="mx-auto max-w-3xl px-4 py-8">
      <PageHeader
        title="Account settings"
        description={user.roles.map((role) => ROLE_LABELS[role]).join(", ")}
        actions={
          // A full page load: the workspace is another application.
          <a
            href={appUrl()}
            className="text-sm font-semibold text-primary underline"
          >
            Back to workspace
          </a>
        }
      />
      <AccountSettings name={user.name} email={user.email} />
    </main>
  );
}
