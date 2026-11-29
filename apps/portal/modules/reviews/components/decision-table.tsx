"use client";

import type { S } from "@/lib/api";
import {
  dateOrNone,
  RecordTable,
  type RecordTableProps,
} from "@/modules/shared";
import { Status } from "@repo/ui/status";
import { humanize } from "@repo/utils";
import { DecisionAuthority } from "./decision-authority";

export function DecisionTable(props: RecordTableProps<S["DecisionOut"]>) {
  return (
    <RecordTable
      {...props}
      name="decisions"
      empty="No decisions recorded"
      columns={[
        {
          header: "Stage",
          filter: true,
          value: (r) => r.stage_name,
          cell: (r) => (
            <>
              <span className="font-semibold">{r.stage_name}</span>
              <span className="block text-xs text-muted">
                Attempt {r.attempt}
              </span>
            </>
          ),
        },
        {
          header: "Outcome",
          filter: true,
          value: (r) => humanize(r.outcome),
          cell: (r) => <Status value={r.outcome} />,
        },
        {
          header: "Decided by",
          value: (r) => r.decided_by,
          cell: (r) => <DecisionAuthority decision={r} />,
        },
        {
          header: "Committee",
          filter: true,
          defaultHidden: true,
          value: (r) => r.committee ?? "None",
          cell: (r) => r.committee ?? "None",
        },
        {
          header: "Comment",
          value: (r) => r.comment,
          cell: (r) => <span className="block max-w-xs">{r.comment}</span>,
        },
        {
          header: "Date",
          value: (r) => r.decided_on,
          cell: (r) => dateOrNone(r.decided_on),
        },
      ]}
    />
  );
}
