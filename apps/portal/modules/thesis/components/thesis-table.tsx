"use client";

import type { S } from "@/lib/api";
import {
  dateOrNone,
  RecordTable,
  type RecordTableProps,
} from "@/modules/shared";
import { Status } from "@repo/ui/status";
import { humanize } from "@repo/utils";

const similarity = (value: number | null) =>
  value === null ? "No record" : `${value}%`;

export function ThesisTable(props: RecordTableProps<S["ThesisOut"]>) {
  return (
    <RecordTable
      {...props}
      name="theses"
      empty="No thesis record"
      columns={[
        { header: "Thesis", value: (r) => r.title, cell: (r) => r.title },
        {
          header: "Status",
          filter: true,
          value: (r) => humanize(r.status),
          cell: (r) => <Status value={r.status} />,
        },
        {
          header: "Similarity",
          value: (r) => r.similarity_percent,
          cell: (r) => similarity(r.similarity_percent),
        },
        {
          header: "Submitted",
          value: (r) => r.submitted_on,
          cell: (r) => dateOrNone(r.submitted_on),
        },
        {
          header: "Completed",
          value: (r) => r.completed_on,
          cell: (r) => dateOrNone(r.completed_on),
        },
      ]}
    />
  );
}
