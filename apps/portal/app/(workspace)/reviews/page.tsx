import { load, type S, type SearchParams } from "@/lib/api";
import { DecisionTable } from "@/modules/records";
import { Pager, ProjectLink } from "@/modules/shared";
import { Card } from "@repo/ui/card";
import { DataTable } from "@repo/ui/data-display";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Reviews" };

export default async function ReviewsPage({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const params = await searchParams;
  const [pending, history] = await Promise.all([
    load<S["PendingOut"][]>("/reviews/pending"),
    load<S["Page_DecisionOut_"]>("/reviews", { cursor: params.cursor }),
  ]);
  return (
    <>
      <PageHeader
        title="Reviews & approvals"
        description="Open a research project to record a decision on its submitted stage."
      />
      <Card title="Waiting for a decision" className="mb-4">
        <DataTable
          empty="Nothing is waiting"
          rows={pending}
          rowKey={(p) => p.stage_id}
          columns={[
            {
              header: "Research",
              cell: (p) => (
                <ProjectLink
                  id={p.project_id}
                  code={p.project_code}
                  title={p.project_title}
                />
              ),
            },
            { header: "Stage", cell: (p) => p.stage_name },
            { header: "Attempt", cell: (p) => p.attempt },
          ]}
        />
      </Card>
      <Card title="Decision history">
        <DecisionTable rows={history.items} />
        <Pager path="/reviews" params={params} next={history.next_cursor} />
      </Card>
    </>
  );
}
