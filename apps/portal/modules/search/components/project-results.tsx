"use client";

import type { S } from "@/lib/api";
import { ProjectLink } from "@/modules/shared";
import { DataTable } from "@repo/ui/data-table";
import { Status } from "@repo/ui/status";

export function ProjectResults({ rows }: { rows: S["ProjectHit"][] }) {
  return (
    <DataTable
      plain
      empty="No research matches"
      rows={rows}
      rowKey={(p) => p.id}
      columns={[
        {
          header: "Research",
          cell: (p) => <ProjectLink id={p.id} code={p.code} title={p.title} />,
        },
        { header: "Status", cell: (p) => <Status value={p.status} /> },
      ]}
    />
  );
}
