"use client";

import type { S } from "@/lib/api";
import { RecordTable, type RecordTableProps } from "@/modules/shared";
import { Status } from "@repo/ui/status";
import { formatDateTime, humanize } from "@repo/utils";
import { RecordResultAction } from "./record-result-action";

export function PresentationTable({
  canRecord = false,
  ...props
}: RecordTableProps<S["PresentationOut"]> & { canRecord?: boolean }) {
  return (
    <RecordTable
      {...props}
      name="presentations"
      empty="No presentations"
      columns={[
        {
          header: "Type",
          filter: true,
          value: (r) => humanize(r.kind),
          cell: (r) => humanize(r.kind),
        },
        {
          header: "When",
          value: (r) => r.scheduled_at,
          cell: (r) => formatDateTime(r.scheduled_at),
        },
        {
          header: "Where",
          filter: true,
          value: (r) => r.venue,
          cell: (r) => r.venue,
        },
        {
          header: "Committee",
          filter: true,
          value: (r) => r.committee ?? "None",
          cell: (r) => r.committee ?? "None",
        },
        {
          header: "Remarks",
          value: (r) => r.remarks,
          cell: (r) => r.remarks || "—",
        },
        {
          header: "Status",
          filter: true,
          value: (r) => humanize(r.status),
          cell: (r) => (
            <div className="grid justify-items-start gap-2">
              <Status value={r.status} />
              {canRecord && r.status === "SCHEDULED" ? (
                <RecordResultAction id={r.id} />
              ) : null}
            </div>
          ),
        },
      ]}
    />
  );
}
