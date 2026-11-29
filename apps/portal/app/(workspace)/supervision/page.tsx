import { loadAll, type S } from "@/lib/api";
import { SupervisorGroups } from "@/modules/supervision";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Supervision" };

export default async function SupervisionPage() {
  const projects = await loadAll<S["ProjectRow"]>("/projects", {
    status: "ACTIVE",
  });
  return (
    <>
      <PageHeader
        title="Supervision"
        description="Active research you can see, grouped by supervisor, with each supervisor's load."
      />
      <SupervisorGroups projects={projects} />
    </>
  );
}
