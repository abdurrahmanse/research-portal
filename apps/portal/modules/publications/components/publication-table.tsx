"use client";

import type { S } from "@/lib/api";
import { RecordTable, type RecordTableProps } from "@/modules/shared";
import { Status } from "@repo/ui/status";
import { formatDate, humanize } from "@repo/utils";

export function PublicationTable(props: RecordTableProps<S["PublicationOut"]>) {
  return (
    <RecordTable
      {...props}
      name="publications"
      empty="No publications"
      columns={[
        {
          header: "Publication",
          value: (r) => `${r.title} — ${r.authors}`,
          cell: (r) => (
            <>
              <span className="font-semibold">{r.title}</span>
              <span className="block text-xs text-muted">{r.authors}</span>
            </>
          ),
        },
        {
          header: "Venue",
          filter: true,
          value: (r) => r.venue,
          cell: (r) => r.venue,
        },
        {
          header: "Venue type",
          filter: true,
          value: (r) => humanize(r.venue_type),
          cell: (r) => humanize(r.venue_type),
        },
        { header: "DOI", value: (r) => r.doi, cell: (r) => r.doi ?? "—" },
        {
          header: "Published",
          value: (r) => r.published_on,
          cell: (r) => (r.published_on ? formatDate(r.published_on) : "—"),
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
