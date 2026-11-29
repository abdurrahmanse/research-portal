"use client";

import type { S } from "@/lib/api";
import { DataTable } from "@repo/ui/data-table";

export function FacultyTable({ rows }: { rows: S["FacultyOut"][] }) {
  return (
    <DataTable
      empty="No faculty"
      name="faculty"
      rows={rows}
      rowKey={(f) => f.id}
      columns={[
        {
          header: "Name",
          value: (f) => f.name,
          cell: (f) => <span className="font-semibold">{f.name}</span>,
        },
        {
          header: "Designation",
          filter: true,
          value: (f) => f.designation,
          cell: (f) => f.designation,
        },
        {
          header: "Department",
          filter: true,
          value: (f) => f.department,
          cell: (f) => f.department,
        },
        { header: "Email", value: (f) => f.email, cell: (f) => f.email },
        {
          header: "Type",
          filter: true,
          value: (f) => (f.is_external ? "External" : "Internal"),
          cell: (f) => (f.is_external ? "External" : "Internal"),
        },
      ]}
    />
  );
}
