import type { S } from "@/lib/api";
import { ProjectLink } from "@/modules/shared";
import { Card } from "@repo/ui/card";
import { EmptyState } from "@repo/ui/states";
import { formatDateTime } from "@repo/utils";

export function ActivityFeed({ items }: { items: S["Dashboard"]["activity"] }) {
  return (
    <Card title="Recent activity" className="mt-4">
      {items.length === 0 ? (
        <EmptyState title="No activity yet" />
      ) : (
        <ol className="divide-y divide-border/20">
          {items.map((item, index) => (
            <li key={index} className="flex flex-wrap gap-x-3 py-2 text-sm">
              <span className="w-44 text-muted">
                {formatDateTime(item.occurred_at)}
              </span>
              <ProjectLink id={item.project_id} code={item.project_code} />
              <span className="min-w-0 flex-1">{item.message}</span>
              <span className="text-muted">{item.actor_name}</span>
            </li>
          ))}
        </ol>
      )}
    </Card>
  );
}
