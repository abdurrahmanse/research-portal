import { load, type S } from "@/lib/api";
import { ProjectList } from "@/modules/research";
import { Card, PageHeader } from "@repo/ui/data-display";
import { EmptyState } from "@repo/ui/states";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Supervision" };

export default async function SupervisionPage() {
  const data = await load<S["Page_ProjectRow_"]>("/projects", {
    status: "ACTIVE",
    limit: 100,
  });
  const groups = Map.groupBy(
    data.items,
    (p) => p.supervisor ?? "No supervisor",
  );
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
