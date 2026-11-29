import { load, loadAll, type S, type SearchParams } from "@/lib/api";
import { Tabs } from "@/modules/shared";
import { PROFILE_TABS, ProfileContent } from "@/modules/students";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Student profile" };

export default async function StudentPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: SearchParams;
}) {
  const { id } = await params;
  const tab = (await searchParams).tab ?? "overview";
  const student = await load<S["StudentOut"]>(`/students/${id}`);
  const projects = await loadAll<S["ProjectRow"]>("/projects", {
    student_id: id,
  });
  const numbers = student.enrollments.map((e) => e.student_no).join(", ");
  return (
    <>
      <PageHeader
        title={student.name}
        description={[numbers, student.email].filter(Boolean).join(" · ")}
      />
      <Tabs base={`/students/${id}`} active={tab} tabs={PROFILE_TABS} />
      <Card>
        {projects.length === 0 && tab !== "overview" ? (
          <p className="text-sm text-muted">
            No research you can see is linked to this student.
          </p>
        ) : (
          <ProfileContent tab={tab} student={student} projects={projects} />
        )}
      </Card>
    </>
  );
}
