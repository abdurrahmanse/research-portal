import { load, type S } from "@/lib/api";
import { requirePermission } from "@repo/auth/server";
import { Card } from "@repo/ui/card";
import { DataTable } from "@repo/ui/data-display";
import { PageHeader } from "@repo/ui/page-header";
import { formatDateTime } from "@repo/utils";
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
  const data = await load<S["Page_AuditOut_"]>(
    `/audit-logs${cursor ? `?cursor=${encodeURIComponent(cursor)}` : ""}`,
  );
  return (
    <>
      <PageHeader
        title="Audit log"
        description="Append-only. Passwords and codes are never recorded."
      />
      <Card>
        <DataTable
          empty="No entries"
          rows={data.items}
          rowKey={(r) => r.id}
          columns={[
            { header: "When", cell: (r) => formatDateTime(r.occurred_at) },
            {
              header: "Action",
              cell: (r) => (
                <span className="font-mono text-xs">{r.action}</span>
              ),
            },
            { header: "Target", cell: (r) => r.target_type ?? "—" },
            { header: "Address", cell: (r) => r.ip_address ?? "—" },
            {
              header: "Details",
              cell: (r) => (
                <span className="font-mono text-xs break-all">
                  {r.details ? JSON.stringify(r.details) : "—"}
                </span>
              ),
            },
          ]}
        />
        {data.next_cursor ? (
          <Link
            className="mt-3 inline-block text-primary underline"
            href={`/audit?cursor=${encodeURIComponent(data.next_cursor)}`}
          >
            Older entries
          </Link>
        ) : null}
      </Card>
    </>
  );
}
