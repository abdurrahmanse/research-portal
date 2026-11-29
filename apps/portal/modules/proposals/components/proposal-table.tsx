"use client";

import type { S } from "@/lib/api";
import {
  dateOrNone,
  RecordTable,
  type RecordTableProps,
} from "@/modules/shared";
import { Status } from "@repo/ui/status";
import { humanize } from "@repo/utils";

export function ProposalTable(props: RecordTableProps<S["ProposalOut"]>) {
  return (
    <RecordTable
      {...props}
      name="proposals"
      empty="No proposals yet"
      columns={[
        {
          header: "Revision",
          value: (r) => r.revision,
          cell: (r) => r.revision,
        },
        {
          header: "Summary",
          value: (r) => r.summary,
          cell: (r) => (
            <span className="line-clamp-3 max-w-md">{r.summary}</span>
          ),
        },
        {
          header: "Submitted",
          value: (r) => r.submitted_on,
          cell: (r) => dateOrNone(r.submitted_on),
        },
        {
          header: "Status",
          filter: true,
          value: (r) => humanize(r.status),
          cell: (r) => <Status value={r.status} />,
        },
      ]}
    />
  );
}
