"use client";

import type { S } from "@/lib/api";
import { DataTable } from "@repo/ui/data-table";
import { StatusBadge } from "@repo/ui/status-badge";
import { formatDateTime, humanize } from "@repo/utils";

const TONES: Record<string, "success" | "warning" | "danger" | "neutral"> = {
  SENT: "success",
  PENDING: "warning",
  FAILED: "danger",
};

export function DeliveryTable({ rows }: { rows: S["DeliveryResponse"][] }) {
  return (
    <DataTable
      empty="No email has been queued"
      name="email-delivery"
      rows={rows}
      rowKey={(r) => r.id}
      columns={[
        {
          header: "Queued",
          value: (r) => r.created_at,
          cell: (r) => formatDateTime(r.created_at),
        },
        {
          header: "To",
          value: (r) => r.recipient,
          cell: (r) => r.recipient ?? "No record",
        },
        {
          header: "Subject",
          filter: true,
          value: (r) => r.subject ?? "No record",
          cell: (r) => r.subject ?? "No record",
        },
        {
          header: "Status",
          filter: true,
          value: (r) => humanize(r.status),
          cell: (r) => (
            <StatusBadge
              tone={TONES[r.status] ?? "neutral"}
              label={humanize(r.status)}
            />
          ),
        },
        {
          header: "Attempts",
          value: (r) => r.attempts,
          cell: (r) => r.attempts,
        },
        { header: "Last error", cell: (r) => r.last_error ?? "—" },
      ]}
    />
  );
}
