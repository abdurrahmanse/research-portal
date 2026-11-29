import { load, type S, type SearchParams } from "@/lib/api";
import {
  PROJECT_TABS,
  ProjectActions,
  ProjectContent,
} from "@/modules/project-workspace";
import { ProjectSummary } from "@/modules/research";
import { Tabs } from "@/modules/shared";
import { requireUser } from "@repo/auth/server";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Research project" };

export default async function ProjectPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: SearchParams;
}) {
  const user = await requireUser();
  const { id } = await params;
  const tab = (await searchParams).tab ?? "workflow";
  const [project, committees] = await Promise.all([
    load<S["ProjectDetail"]>(`/projects/${id}`),
    load<S["CommitteeOut"][]>("/committees"),
  ]);
  const shared = {
    tab,
    project,
    committees,
    canIssue: user.permissions.includes("certificates:issue"),
  };
  return (
    <>
      <PageHeader
        title={project.title}
        description={`${project.code} · ${project.program} · ${project.department}`}
        actions={<ProjectActions {...shared} />}
      />
      <ProjectSummary project={project} />
      <Tabs base={`/projects/${id}`} active={tab} tabs={PROJECT_TABS} />
      <Card>
        <ProjectContent {...shared} />
      </Card>
    </>
  );
}
