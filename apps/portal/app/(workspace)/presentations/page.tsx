import { loadAll, type S } from "@/lib/api";
import { PresentationTable } from "@/modules/presentations";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Presentations" };

export default async function Page() {
  const rows = await loadAll<S["PresentationOut"]>("/presentations");
  return (
    <>
      <PageHeader
        title="Presentations"
        description="Presentations and defenses. Schedule them from a research project."
      />
      <Card>
        <PresentationTable rows={rows} />
      </Card>
    </>
  );
}
