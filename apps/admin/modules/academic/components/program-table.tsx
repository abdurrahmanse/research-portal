"use client";

import type { S } from "@/lib/api";
import { DataTable } from "@repo/ui/data-table";
import { humanize } from "@repo/utils";

export function ProgramTable({
  programs,
  departments,
}: {
  programs: S["ProgramOut"][];
  departments: S["DepartmentOut"][];
}) {
  const names = new Map(departments.map((d) => [d.id, d.name]));
  return (
    <DataTable
      empty="No programs"
      name="programs"
      rows={programs}
      rowKey={(p) => p.id}
      columns={[
        { header: "Code", value: (p) => p.code, cell: (p) => p.code },
        { header: "Program", value: (p) => p.name, cell: (p) => p.name },
        {
          header: "Level",
          filter: true,
          value: (p) => humanize(p.level),
          cell: (p) => humanize(p.level),
        },
        {
          header: "Department",
          filter: true,
          value: (p) => names.get(p.department_id),
          cell: (p) => names.get(p.department_id),
        },
      ]}
    />
  );
}
