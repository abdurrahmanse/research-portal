import { loadAll, type S } from "@/lib/api";
import { ProgressTable } from "@/modules/progress";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Progress" };

export default async function Page() {
  const rows = await loadAll<S["ReportOut"]>("/progress-reports");
  return (
    <>
      <PageHeader
        title="Progress"
        description="Progress reports with supervisor feedback."
      />
      <Card>
        <ProgressTable rows={rows} />
      </Card>
    </>
  );
}
