import { load, type S, type SearchParams } from "@/lib/api";
import { PresentationTable } from "@/modules/records";
import { Pager } from "@/modules/shared";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Presentations" };

export default async function Page({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const params = await searchParams;
  const data = await load<{
    items: S["PresentationOut"][];
    next_cursor: string | null;
  }>("/presentations", { cursor: params.cursor });
  return (
    <>
      <PageHeader
        title="Presentations"
        description="Presentations and defenses. Schedule them from a research project."
      />
      <Card>
        <PresentationTable rows={data.items} />
        <Pager path="/presentations" params={params} next={data.next_cursor} />
      </Card>
    </>
  );
}
