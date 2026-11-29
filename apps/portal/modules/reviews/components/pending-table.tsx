"use client";

import type { S } from "@/lib/api";
import { ProjectLink } from "@/modules/shared";
import { DataTable } from "@repo/ui/data-table";

export function PendingTable({ rows }: { rows: S["PendingOut"][] }) {
  return (
    <DataTable
      empty="Nothing is waiting"
      name="waiting-for-decision"
      rows={rows}
      rowKey={(p) => p.stage_id}
      columns={[
        {
          header: "Research",
          value: (p) => `${p.project_code} ${p.project_title}`,
          cell: (p) => (
            <ProjectLink
              id={p.project_id}
              code={p.project_code}
              title={p.project_title}
            />
          ),
        },
        {
          header: "Stage",
          filter: true,
          value: (p) => p.stage_name,
          cell: (p) => p.stage_name,
        },
        { header: "Attempt", value: (p) => p.attempt, cell: (p) => p.attempt },
      ]}
    />
  );
}
