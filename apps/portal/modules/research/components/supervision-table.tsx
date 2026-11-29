"use client";

import type { S } from "@/lib/api";
import { DataTable, type Column } from "@repo/ui/data-table";
import { formatDate, humanize } from "@repo/utils";

type Row = S["SupervisorRef"] & { code?: string };

export function SupervisionTable({ rows }: { rows: Row[] }) {
  const columns: Column<Row>[] = [
    { header: "Teacher", cell: (s) => s.name },
    { header: "Role", cell: (s) => humanize(s.role) },
    { header: "From", cell: (s) => formatDate(s.started_on) },
    {
      header: "To",
      cell: (s) => (s.ended_on ? formatDate(s.ended_on) : "Present"),
    },
  ];
  if (rows.some((r) => r.code))
    columns.unshift({ header: "Research", cell: (s) => s.code });
  return (
    <DataTable
      plain
      empty="No supervision on record"
      rows={rows}
      rowKey={(s) => `${s.code}-${s.faculty_id}-${s.role}-${s.started_on}`}
      columns={columns}
    />
  );
}
