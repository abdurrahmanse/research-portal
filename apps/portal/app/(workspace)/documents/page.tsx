import { load, type S, type SearchParams } from "@/lib/api";
import { DocumentTable, IssuedTable } from "@/modules/records";
import { Pager, Tabs } from "@/modules/shared";
import { requireUser } from "@repo/auth/server";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Documents and certificates" };

export default async function DocumentsPage({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const user = await requireUser();
  const params = await searchParams;
  const tab = params.tab ?? "issued";
  const data = await load<{ items: unknown[]; next_cursor: string | null }>(
    tab === "files" ? "/documents" : "/certificates",
    { cursor: params.cursor },
  );
  return (
    <>
      <PageHeader
        title="Documents & certificates"
        description="Generate new documents from a research project's Certificates tab."
      />
      <Tabs
        base="/documents"
        active={tab}
        tabs={[
          ["issued", "Certificates and applications"],
          ["files", "Uploaded files"],
        ]}
      />
      <Card>
        {tab === "files" ? (
          <DocumentTable rows={data.items as S["DocumentOut"][]} />
        ) : (
          <IssuedTable
            rows={data.items as S["IssuedOut"][]}
            canRevoke={user.permissions.includes("certificates:issue")}
          />
        )}
        <Pager path="/documents" params={params} next={data.next_cursor} />
      </Card>
    </>
  );
}
