import { loadAll, type S } from "@/lib/api";
import { PublicationTable } from "@/modules/publications";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Publications" };

export default async function Page() {
  const rows = await loadAll<S["PublicationOut"]>("/publications");
  return (
    <>
      <PageHeader
        title="Publications"
        description="Journal and conference papers linked to research."
      />
      <Card>
        <PublicationTable rows={rows} />
      </Card>
    </>
  );
}
