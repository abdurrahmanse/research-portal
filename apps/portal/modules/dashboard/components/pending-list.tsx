import type { S } from "@/lib/api";
import { ProjectLink } from "@/modules/shared";
import { Card } from "@repo/ui/card";
import { EmptyState } from "@repo/ui/states";

export function PendingList({ items }: { items: S["Dashboard"]["pending"] }) {
  return (
    <Card title="Waiting for a decision">
      {items.length === 0 ? (
        <EmptyState title="Nothing is waiting" />
      ) : (
        <ul className="divide-y divide-border/20">
          {items.map((item) => (
            <li
              key={`${item.project_id}-${item.stage_name}`}
              className="flex justify-between gap-3 py-2 text-sm"
            >
              <ProjectLink id={item.project_id} code={item.project_code} />
              <span>{item.stage_name}</span>
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}
