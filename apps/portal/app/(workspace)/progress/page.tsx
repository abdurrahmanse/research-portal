import { load, type S, type SearchParams } from "@/lib/api";
import { ProgressTable } from "@/modules/records";
import { Pager } from "@/modules/shared";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Progress" };

export default async function Page({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const params = await searchParams;
  const data = await load<{
    items: S["ReportOut"][];
    next_cursor: string | null;
  }>("/progress-reports", { cursor: params.cursor });
  return (
    <>
      <PageHeader
        title="Progress"
        description="Progress reports with supervisor feedback."
      />
      <Card>
        <ProgressTable rows={data.items} />
        <Pager path="/progress" params={params} next={data.next_cursor} />
      </Card>
    </>
  );
}
