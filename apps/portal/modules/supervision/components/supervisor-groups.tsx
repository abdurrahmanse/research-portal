import type { S } from "@/lib/api";
import { ProjectsTable } from "@/modules/research";
import { Card } from "@repo/ui/card";
import { EmptyState } from "@repo/ui/states";

export function SupervisorGroups({
  projects,
}: {
  projects: S["ProjectRow"][];
}) {
  const groups = [
    ...Map.groupBy(projects, (p) => p.supervisor ?? "No supervisor"),
  ].sort(([a], [b]) => a.localeCompare(b));
  if (groups.length === 0) return <EmptyState title="No active supervision" />;
  return (
    <div className="grid gap-4">
      {groups.map(([name, items]) => (
        <Card key={name} title={`${name} (${items.length} active)`}>
          <ProjectsTable rows={items} plain />
        </Card>
      ))}
    </div>
  );
}
