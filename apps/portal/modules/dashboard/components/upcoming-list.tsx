import type { S } from "@/lib/api";
import { ProjectLink } from "@/modules/shared";
import { Card } from "@repo/ui/card";
import { EmptyState } from "@repo/ui/states";
import { formatDateTime, humanize } from "@repo/utils";

export function UpcomingList({ items }: { items: S["Dashboard"]["upcoming"] }) {
  return (
    <Card title="Upcoming presentations">
      {items.length === 0 ? (
        <EmptyState title="Nothing is scheduled" />
      ) : (
        <ul className="divide-y divide-border/20">
          {items.map((item) => (
            <li
              key={`${item.project_id}-${item.scheduled_at}`}
              className="flex flex-wrap justify-between gap-2 py-2 text-sm"
            >
              <ProjectLink id={item.project_id} code={item.project_code} />
              <span>{humanize(item.kind)}</span>
              <span className="text-muted">
                {formatDateTime(item.scheduled_at)} · {item.venue}
              </span>
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}
