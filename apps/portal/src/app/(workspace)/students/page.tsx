import { load, type S, type SearchParams } from "@/lib/api";
import { Action, Filter, Pager } from "@/modules/shared";
import { requireUser } from "@repo/auth/server";
import { Card } from "@repo/ui/card";
import { DataTable } from "@repo/ui/data-display";
import { PageHeader } from "@repo/ui/page-header";
import { Status } from "@repo/ui/status";
import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = { title: "Students" };

export default async function StudentsPage({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const user = await requireUser();
  const params = await searchParams;
  const [data, structure] = await Promise.all([
    load<S["Page_StudentOut_"]>("/students", {
      q: params.q,
      cursor: params.cursor,
    }),
    load<S["Structure"]>("/academic"),
  ]);
  return (
    <>
      <PageHeader
        title="Students"
        description="Student records are kept by faculty. Students do not sign in."
        actions={
          user.permissions.includes("students:manage") ? (
            <Action
              label="Add student"
              variant="primary"
              title="Add a student"
              description="Creates the profile and the first enrollment."
              path="/students"
              success="Student added."
              fields={[
                { name: "name", label: "Full name" },
                {
                  name: "student_no",
                  label: "Student ID",
                  hint: "Letters, digits and hyphens.",
                },
                { name: "email", label: "Email", optional: true },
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
                  name: "session_id",
                  label: "Session",
                  type: "select",
                  options: structure.sessions.map((s) => ({
                    value: s.id,
                    label: s.name,
                  })),
                },
              ]}
            />
          ) : null
        }
      />
      <Card>
        <Filter q={params.q} placeholder="Student ID or name" />
        <DataTable
          empty="No students found"
          rows={data.items}
          rowKey={(s) => s.id}
          columns={[
            {
              header: "Student ID",
              cell: (s) => (
                <span className="font-mono">
                  {s.enrollments.map((e) => e.student_no).join(", ")}
                </span>
              ),
            },
            {
              header: "Name",
              cell: (s) => (
                <Link
                  href={`/students/${s.id}`}
                  className="font-semibold text-primary underline"
                >
                  {s.name}
                </Link>
              ),
            },
            {
              header: "Program",
              cell: (s) => s.enrollments.map((e) => e.program).join(", "),
            },
            {
              header: "Session",
              cell: (s) => s.enrollments.map((e) => e.session).join(", "),
            },
            {
              header: "Status",
              cell: (s) =>
                s.enrollments.map((e) => (
                  <Status key={e.id} value={e.status} />
                )),
            },
          ]}
        />
        <Pager path="/students" params={params} next={data.next_cursor} />
      </Card>
    </>
  );
}
