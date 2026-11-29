import { load, type S, type SearchParams } from "@/lib/api";
import { ThesisTable } from "@/modules/records";
import { Pager } from "@/modules/shared";
import { Card, PageHeader } from "@repo/ui/data-display";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Thesis" };

export default async function Page({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const params = await searchParams;
  const data = await load<{
    items: S["ThesisOut"][];
    next_cursor: string | null;
  }>("/theses", { cursor: params.cursor });
  return (
    <>
      <PageHeader
        title="Thesis"
        description="Thesis submission, examination and completion."
      />
      <Card>
        <ThesisTable rows={data.items} />
        <Pager path="/thesis" params={params} next={data.next_cursor} />
      </Card>
    </>
  );
}
