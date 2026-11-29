"use client";

import type { S } from "@/lib/api";
import { DataTable } from "@repo/ui/data-table";
import { formatDate } from "@repo/utils";

export function SessionTable({ sessions }: { sessions: S["SessionOut"][] }) {
  return (
    <DataTable
      plain
      empty="No sessions"
      rows={sessions}
      rowKey={(s) => s.id}
      columns={[
        { header: "Session", value: (s) => s.name, cell: (s) => s.name },
        { header: "Starts", cell: (s) => formatDate(s.starts_on) },
        { header: "Ends", cell: (s) => formatDate(s.ends_on) },
      ]}
    />
  );
}
