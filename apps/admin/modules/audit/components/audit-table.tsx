"use client";

import type { S } from "@/lib/api";
import { DataTable } from "@repo/ui/data-table";
import { formatDateTime } from "@repo/utils";

const details = (entry: S["AuditOut"]) =>
  entry.details ? JSON.stringify(entry.details) : "";

export function AuditTable({ rows }: { rows: S["AuditOut"][] }) {
  return (
    <DataTable
      empty="No entries"
      name="audit-log"
      rows={rows}
      rowKey={(r) => r.id}
      columns={[
        {
          header: "When",
          value: (r) => r.occurred_at,
          cell: (r) => formatDateTime(r.occurred_at),
        },
        {
          header: "Action",
          filter: true,
          value: (r) => r.action,
          cell: (r) => <span className="font-mono text-xs">{r.action}</span>,
        },
        {
          header: "Target",
          filter: true,
          value: (r) => r.target_type ?? "None",
          cell: (r) => r.target_type ?? "—",
        },
        {
          header: "Address",
          filter: true,
          value: (r) => r.ip_address ?? "None",
          cell: (r) => r.ip_address ?? "—",
        },
        {
          header: "Details",
          value: details,
          cell: (r) => (
            <span className="font-mono text-xs break-all">
              {details(r) || "—"}
            </span>
          ),
        },
      ]}
    />
  );
}
