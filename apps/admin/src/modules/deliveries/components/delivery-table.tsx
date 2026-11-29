import type { S } from "@/lib/api";
import { DataTable } from "@repo/ui/data-display";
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
      rows={rows}
      rowKey={(r) => r.id}
      columns={[
        { header: "Queued", cell: (r) => formatDateTime(r.created_at) },
        { header: "To", cell: (r) => r.recipient ?? "No record" },
        { header: "Subject", cell: (r) => r.subject ?? "No record" },
        {
          header: "Status",
          cell: (r) => (
            <StatusBadge
              tone={TONES[r.status] ?? "neutral"}
              label={humanize(r.status)}
            />
          ),
        },
        { header: "Attempts", cell: (r) => r.attempts },
        { header: "Last error", cell: (r) => r.last_error ?? "—" },
      ]}
    />
  );
}
