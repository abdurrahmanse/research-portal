import { load, loadAll, type S } from "@/lib/api";
import { ProjectsTable, RegisterResearchAction } from "@/modules/research";
import { requireUser } from "@repo/auth/server";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Research projects" };

export default async function ProjectsPage() {
  const user = await requireUser();
  const [projects, structure] = await Promise.all([
    loadAll<S["ProjectRow"]>("/projects"),
    load<S["Structure"]>("/academic"),
  ]);
  return (
    <>
      <PageHeader
        title="Research projects"
        description="Search, filter and export the research you can see."
        actions={
          user.permissions.includes("research:manage") ? (
            <RegisterResearchAction structure={structure} />
          ) : null
        }
      />
      <Card>
        <ProjectsTable rows={projects} />
      </Card>
    </>
  );
}
