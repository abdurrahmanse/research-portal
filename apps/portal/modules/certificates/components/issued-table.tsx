"use client";

import type { S } from "@/lib/api";
import { RecordTable, type RecordTableProps } from "@/modules/shared";
import { Status } from "@repo/ui/status";
import { formatDate, humanize } from "@repo/utils";
import { IssuedActions } from "./issued-actions";

export function IssuedTable({
  canRevoke = false,
  ...props
}: RecordTableProps<S["IssuedOut"]> & { canRevoke?: boolean }) {
  return (
    <RecordTable
      {...props}
      name="issued-documents"
      empty="Nothing has been issued"
      columns={[
        {
          header: "Document",
          filter: true,
          value: (r) => humanize(r.kind),
          cell: (r) => (
            <span className="font-semibold">{humanize(r.kind)}</span>
          ),
        },
        {
          header: "Serial number",
          value: (r) => r.serial_no,
          cell: (r) => <span className="font-mono text-xs">{r.serial_no}</span>,
        },
        {
          header: "Student",
          value: (r) => r.student_name,
          cell: (r) => r.student_name,
        },
        {
          header: "Issued",
          value: (r) => r.issued_on,
          cell: (r) => `${formatDate(r.issued_on)} by ${r.issued_by}`,
        },
        {
          header: "Status",
          filter: true,
          value: (r) => humanize(r.status),
          cell: (r) => <Status value={r.status} />,
        },
        {
          header: "Actions",
          cell: (r) => <IssuedActions item={r} canRevoke={canRevoke} />,
        },
      ]}
    />
  );
}
