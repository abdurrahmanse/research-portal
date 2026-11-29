"use client";

import type { S } from "@/lib/api";
import { StudentLink } from "@/modules/shared";
import { DataTable } from "@repo/ui/data-table";

export function TeamTable({ rows }: { rows: S["StudentRef"][] }) {
  return (
    <DataTable
      plain
      empty="No students"
      rows={rows}
      rowKey={(s) => s.id}
      columns={[
        {
          header: "Student ID",
          cell: (s) => <span className="font-mono">{s.student_no}</span>,
        },
        {
          header: "Student",
          cell: (s) => <StudentLink id={s.id} name={s.name} />,
        },
      ]}
    />
  );
}
