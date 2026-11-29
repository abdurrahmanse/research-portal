import { load, loadAll, type S } from "@/lib/api";
import { DecisionTable, PendingTable } from "@/modules/reviews";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Reviews" };

export default async function ReviewsPage() {
  const [pending, history] = await Promise.all([
    load<S["PendingOut"][]>("/reviews/pending"),
    loadAll<S["DecisionOut"]>("/reviews"),
  ]);
  return (
    <>
      <PageHeader
        title="Reviews & approvals"
        description="Open a research project to record a decision on its submitted stage."
      />
      <Card title="Waiting for a decision" className="mb-4">
        <PendingTable rows={pending} />
      </Card>
      <Card title="Decision history">
        <DecisionTable rows={history} />
      </Card>
    </>
  );
}
