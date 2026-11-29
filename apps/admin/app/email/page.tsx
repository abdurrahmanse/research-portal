import { load, type S } from "@/lib/api";
import { DeliveryTable } from "@/modules/deliveries";
import { requirePermission } from "@repo/auth/server";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Email delivery" };

export default async function EmailPage() {
  await requirePermission("accounts:view");
  const rows = await load<S["DeliveryResponse"][]>(
    "/admin/email-deliveries?limit=100",
  );
  return (
    <>
      <PageHeader
        title="Email delivery"
        description="The latest 100 messages. Message contents and codes are never shown."
      />
      <Card>
        <DeliveryTable rows={rows} />
      </Card>
    </>
  );
}
