import { load, type S, type SearchParams } from "@/lib/api";
import { ProjectList } from "@/modules/research";
import { Filter, Pager } from "@/modules/shared";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Archive" };

export default async function ArchivePage({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const params = await searchParams;
  const data = await load<S["Page_ProjectRow_"]>("/projects", {
    status: "COMPLETED",
    q: params.q,
    cursor: params.cursor,
  });
  return (
    <>
      <PageHeader
        title="Research archive"
        description="Completed research, including imported historical records. Missing facts are shown as missing, never guessed."
      />
      <Card>
        <Filter q={params.q} placeholder="Title, code or student ID" />
        <ProjectList rows={data.items} />
        <Pager path="/archive" params={params} next={data.next_cursor} />
      </Card>
    </>
  );
}
