import { loadAll, type S, type SearchParams } from "@/lib/api";
import { IssuedTable } from "@/modules/certificates";
import { DocumentTable } from "@/modules/documents";
import { Tabs } from "@/modules/shared";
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
  const tab = (await searchParams).tab ?? "issued";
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
          <DocumentTable rows={await loadAll<S["DocumentOut"]>("/documents")} />
        ) : (
          <IssuedTable
            rows={await loadAll<S["IssuedOut"]>("/certificates")}
            canRevoke={user.permissions.includes("certificates:issue")}
          />
        )}
      </Card>
    </>
  );
}
