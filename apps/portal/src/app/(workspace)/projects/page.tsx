import { load, type S, type SearchParams } from "@/lib/api";
import { ProjectList } from "@/modules/research";
import { Action, Filter, Pager } from "@/modules/shared";
import { requireUser } from "@repo/auth/server";
import { Card, PageHeader } from "@repo/ui/data-display";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Research projects" };

export default async function ProjectsPage({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const user = await requireUser();
  const params = await searchParams;
  const manage = user.permissions.includes("research:manage");
  const [data, structure, faculty, students] = await Promise.all([
    load<S["Page_ProjectRow_"]>("/projects", {
      q: params.q,
      status: params.status,
      cursor: params.cursor,
    }),
    load<S["Structure"]>("/academic"),
    load<S["Page_FacultyOut_"]>("/faculty", { limit: 100 }),
    load<S["Page_StudentOut_"]>("/students", { limit: 100 }),
  ]);
  return (
    <>
      <PageHeader
        title="Research projects"
        description="Search by title, code, student name or student ID."
        actions={
          manage ? (
            <Action
              label="Register research"
              variant="primary"
              title="Register a research project"
              description="The program's current workflow template is attached."
              path="/projects"
              success="Research registered."
              fields={[
                { name: "title", label: "Title" },
                {
                  name: "abstract",
                  label: "Abstract",
                  type: "textarea",
                  optional: true,
                },
                {
                  name: "program_id",
                  label: "Program",
                  type: "select",
                  options: structure.programs.map((p) => ({
                    value: p.id,
                    label: p.name,
                  })),
                },
                {
                  name: "enrollment_ids",
                  label: "Students (same program)",
                  type: "checklist",
                  options: students.items.flatMap((s) =>
                    s.enrollments
                      .filter((e) => e.status === "ENROLLED")
                      .map((e) => ({
                        value: e.id,
                        label: `${e.student_no} ${s.name} (${e.program})`,
                      })),
                  ),
                },
                {
                  name: "supervisor_id",
                  label: "Supervisor",
                  type: "select",
                  options: faculty.items.map((f) => ({
                    value: f.id,
                    label: `${f.name} (${f.department})`,
                  })),
                },
              ]}
            />
          ) : null
        }
      />
      <Card>
        <Filter
          q={params.q}
          placeholder="Title, code or student ID"
          select={{
            name: "status",
            label: "Status",
            value: params.status,
            options: ["ACTIVE", "ON_HOLD", "COMPLETED", "DISCONTINUED"],
          }}
        />
        <ProjectList rows={data.items} />
        <Pager path="/projects" params={params} next={data.next_cursor} />
      </Card>
    </>
  );
}
