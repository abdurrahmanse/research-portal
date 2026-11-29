"use client";

import type { S } from "@/lib/api";
import { RecordTable, type RecordTableProps } from "@/modules/shared";
import { humanize } from "@repo/utils";
import { VersionList } from "./version-list";

export function DocumentTable(props: RecordTableProps<S["DocumentOut"]>) {
  return (
    <RecordTable
      {...props}
      name="documents"
      empty="No documents uploaded"
      columns={[
        {
          header: "Document",
          value: (r) => r.title,
          cell: (r) => <span className="font-semibold">{r.title}</span>,
        },
        {
          header: "Type",
          filter: true,
          value: (r) => humanize(r.kind),
          cell: (r) => humanize(r.kind),
        },
        {
          header: "Versions",
          value: (r) => r.versions.length,
          cell: (r) => <VersionList versions={r.versions} />,
        },
      ]}
    />
  );
}
