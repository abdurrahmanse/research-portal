import { loadAll, type S } from "@/lib/api";
import { ProposalTable } from "@/modules/proposals";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Proposals" };

export default async function Page() {
  const rows = await loadAll<S["ProposalOut"]>("/proposals");
  return (
    <>
      <PageHeader
        title="Proposals"
        description="Every revision is preserved. Open a research project to submit a new one."
      />
      <Card>
        <ProposalTable rows={rows} />
      </Card>
    </>
  );
}
