import { loadAll, type S } from "@/lib/api";
import { ProjectsTable } from "@/modules/research";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Archive" };

export default async function ArchivePage() {
  const projects = await loadAll<S["ProjectRow"]>("/projects", {
    status: "COMPLETED",
  });
  return (
    <>
      <PageHeader
        title="Research archive"
        description="Completed research, including imported historical records. Missing facts are shown as missing, never guessed."
      />
      <Card>
        <ProjectsTable rows={projects} />
      </Card>
    </>
  );
}
