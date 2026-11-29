import { load, type S } from "@/lib/api";
import { BarList, Card, PageHeader } from "@repo/ui/data-display";
import { humanize } from "@repo/utils";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Reports" };

function tally<T>(rows: T[], key: (row: T) => string): [string, number][] {
  return [...Map.groupBy(rows, key)]
    .map(([name, items]): [string, number] => [name, items.length])
    .sort(([a], [b]) => a.localeCompare(b));
}

export default async function ReportsPage() {
  const [dashboard, first] = await Promise.all([
    load<S["Dashboard"]>("/dashboard"),
    load<S["Page_ProjectRow_"]>("/projects", { limit: 100 }),
  ]);
  const projects = first.items;
  return (
    <>
      <PageHeader
        title="Reports"
        description={
          first.next_cursor
            ? "Breakdowns cover the newest 100 projects you can see."
            : "Breakdowns of the research you can see."
        }
      />
      <div className="grid gap-4 xl:grid-cols-2">
        <Card title="By status">
          <BarList
            data={Object.entries(dashboard.by_status).map(([k, v]) => [
              humanize(k),
              v,
            ])}
          />
        </Card>
        <Card title="By starting year">
          <BarList data={Object.entries(dashboard.by_year)} />
        </Card>
        <Card title="By department">
          <BarList data={tally(projects, (p) => p.department)} />
        </Card>
        <Card title="By program">
          <BarList data={tally(projects, (p) => p.program)} />
        </Card>
        <Card
          title="Active research by current stage"
          className="xl:col-span-2"
        >
          <BarList
            data={tally(
              projects.filter((p) => p.status === "ACTIVE"),
              (p) => p.current_stage ?? "Done",
            )}
          />
        </Card>
      </div>
    </>
  );
}
