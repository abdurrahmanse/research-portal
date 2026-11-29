import { loadAll, type S } from "@/lib/api";
import { ThesisTable } from "@/modules/thesis";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Thesis" };

export default async function Page() {
  const rows = await loadAll<S["ThesisOut"]>("/theses");
  return (
    <>
      <PageHeader
        title="Thesis"
        description="Thesis submission, examination and completion."
      />
      <Card>
        <ThesisTable rows={rows} />
      </Card>
    </>
  );
}
