import { load, type S } from "@/lib/api";
import { AuditTable } from "@/modules/audit";
import { requirePermission } from "@repo/auth/server";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = { title: "Audit log" };

export default async function AuditPage({
  searchParams,
}: {
  searchParams: Promise<{ cursor?: string }>;
}) {
  await requirePermission("audit:view");
  const { cursor } = await searchParams;
  // The log grows without limit, so it is read 100 entries at a time.
  const query = new URLSearchParams({
    limit: "100",
    ...(cursor ? { cursor } : {}),
  });
  const data = await load<S["Page_AuditOut_"]>(`/audit-logs?${query}`);
  return (
    <>
      <PageHeader
        title="Audit log"
        description="Append-only. Filters and export cover the 100 entries shown. Passwords and codes are never recorded."
      />
      <Card>
        <AuditTable rows={data.items} />
        {data.next_cursor ? (
          <Link
            className="mt-3 inline-block text-primary underline"
            href={`/audit?cursor=${encodeURIComponent(data.next_cursor)}`}
          >
            Load older entries
          </Link>
        ) : null}
      </Card>
    </>
  );
}
