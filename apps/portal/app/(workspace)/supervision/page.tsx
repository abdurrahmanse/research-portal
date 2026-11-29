import { loadAll, type S } from "@/lib/api";
import { ProjectList } from "@/modules/research";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import { EmptyState } from "@repo/ui/states";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Supervision" };

export default async function SupervisionPage() {
  const items = await loadAll<S["ProjectRow"]>("/projects", {
    status: "ACTIVE",
  });
  const groups = Map.groupBy(items, (p) => p.supervisor ?? "No supervisor");
  return (
    <>
      <PageHeader
        title="Supervision"
        description="Active research you can see, grouped by supervisor, with each supervisor's load."
      />
      {groups.size === 0 ? <EmptyState title="No active supervision" /> : null}
      <div className="grid gap-4">
        {[...groups]
          .sort(([a], [b]) => a.localeCompare(b))
          .map(([name, projects]) => (
            <Card key={name} title={`${name} (${projects.length} active)`}>
              <ProjectList rows={projects} />
            </Card>
          ))}
      </div>
    </>
  );
}
