import type { S } from "@/lib/api";
import { EmptyState } from "@repo/ui/states";
import { formatDate } from "@repo/utils";

export function Timeline({ events }: { events: S["EventOut"][] }) {
  if (events.length === 0) return <EmptyState title="No events recorded" />;
  return (
    <ol className="border-l-2 border-progress/40">
      {events.map((event, index) => (
        <li key={index} className="relative pb-3 pl-4 text-sm">
          <span
            aria-hidden
            className="absolute top-1.5 -left-[5px] size-2 rounded-full bg-progress"
          />
          <p>{event.message}</p>
          <p className="text-xs text-muted">
            {formatDate(event.occurred_at)} · {event.actor_name}
          </p>
        </li>
      ))}
    </ol>
  );
}
