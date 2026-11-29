"use client";

import type { S } from "@/lib/api";
import { DataTable } from "@repo/ui/data-table";
import { Status } from "@repo/ui/status";
import { humanize } from "@repo/utils";

export function EnrollmentTable({ rows }: { rows: S["EnrollmentOut"][] }) {
  return (
    <DataTable
      plain
      empty="No enrollment"
      rows={rows}
      rowKey={(e) => e.id}
      columns={[
        {
          header: "Student ID",
          cell: (e) => <span className="font-mono">{e.student_no}</span>,
        },
        {
          header: "Program",
          cell: (e) => `${e.program} (${humanize(e.level)})`,
        },
        { header: "Session", cell: (e) => e.session },
        { header: "Status", cell: (e) => <Status value={e.status} /> },
      ]}
    />
  );
}
