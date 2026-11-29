import { load, type S } from "@/lib/api";
import { BarList } from "@repo/ui/bar-list";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import { humanize } from "@repo/utils";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Reports" };

export default async function ReportsPage() {
  // The database counts every visible project; nothing stops at a page.
  const data = await load<S["Dashboard"]>("/dashboard");
  return (
    <>
      <PageHeader
        title="Reports"
        description="Breakdowns of all the research you can see."
      />
      <div className="grid gap-4 xl:grid-cols-2">
        <Card title="By status">
          <BarList
            data={Object.entries(data.by_status).map(([k, v]) => [
              humanize(k),
              v,
            ])}
          />
        </Card>
        <Card title="By starting year">
          <BarList data={Object.entries(data.by_year)} />
        </Card>
        <Card title="By department">
          <BarList data={Object.entries(data.by_department)} />
        </Card>
        <Card title="By program">
          <BarList data={Object.entries(data.by_program)} />
        </Card>
        <Card
          title="Active research by current stage"
          className="xl:col-span-2"
        >
          <BarList data={Object.entries(data.by_stage)} />
        </Card>
      </div>
    </>
  );
}
