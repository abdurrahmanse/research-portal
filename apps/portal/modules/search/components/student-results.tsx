"use client";

import type { S } from "@/lib/api";
import { StudentLink } from "@/modules/shared";
import { DataTable } from "@repo/ui/data-table";

export function StudentResults({ rows }: { rows: S["StudentHit"][] }) {
  return (
    <DataTable
      plain
      empty="No students match"
      rows={rows}
      rowKey={(s) => `${s.student_id}-${s.student_no}`}
      columns={[
        {
          header: "Student ID",
          cell: (s) => <span className="font-mono">{s.student_no}</span>,
        },
        {
          header: "Name",
          cell: (s) => <StudentLink id={s.student_id} name={s.name} />,
        },
      ]}
    />
  );
}
