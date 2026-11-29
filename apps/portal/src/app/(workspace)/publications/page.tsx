import { load, type S, type SearchParams } from "@/lib/api";
import { PublicationTable } from "@/modules/records";
import { Pager } from "@/modules/shared";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Publications" };

export default async function Page({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const params = await searchParams;
  const data = await load<{
    items: S["PublicationOut"][];
    next_cursor: string | null;
  }>("/publications", { cursor: params.cursor });
  return (
    <>
      <PageHeader
        title="Publications"
        description="Journal and conference papers linked to research."
      />
      <Card>
        <PublicationTable rows={data.items} />
        <Pager path="/publications" params={params} next={data.next_cursor} />
      </Card>
    </>
  );
}
