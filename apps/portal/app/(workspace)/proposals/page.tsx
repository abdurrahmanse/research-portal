import { load, type S, type SearchParams } from "@/lib/api";
import { ProposalTable } from "@/modules/records";
import { Pager } from "@/modules/shared";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Proposals" };

export default async function Page({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const params = await searchParams;
  const data = await load<{
    items: S["ProposalOut"][];
    next_cursor: string | null;
  }>("/proposals", { cursor: params.cursor });
  return (
    <>
      <PageHeader
        title="Proposals"
        description="Every revision is preserved. Open a research project to submit a new one."
      />
      <Card>
        <ProposalTable rows={data.items} />
        <Pager path="/proposals" params={params} next={data.next_cursor} />
      </Card>
    </>
  );
}
