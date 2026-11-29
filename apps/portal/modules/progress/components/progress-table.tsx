"use client";

import type { S } from "@/lib/api";
import {
  dateOrNone,
  RecordTable,
  type RecordTableProps,
} from "@/modules/shared";
import { PercentBar } from "./percent-bar";

export function ProgressTable(props: RecordTableProps<S["ReportOut"]>) {
  return (
    <RecordTable
      {...props}
      name="progress-reports"
      empty="No progress reports"
      columns={[
        {
          header: "Period",
          filter: true,
          value: (r) => r.period,
          cell: (r) => r.period,
        },
        {
          header: "Progress",
          value: (r) => r.percent,
          cell: (r) => <PercentBar value={r.percent} />,
        },
        {
          header: "Summary",
          value: (r) => r.summary,
          cell: (r) => <span className="block max-w-sm">{r.summary}</span>,
        },
        {
          header: "Supervisor feedback",
          value: (r) => r.feedback,
          cell: (r) => r.feedback || "—",
        },
        {
          header: "Submitted",
          value: (r) => r.submitted_on,
          cell: (r) => dateOrNone(r.submitted_on),
        },
      ]}
    />
  );
}
