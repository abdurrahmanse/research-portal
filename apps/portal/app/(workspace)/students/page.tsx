import { load, loadAll, type S } from "@/lib/api";
import { AddStudentAction, StudentsTable } from "@/modules/students";
import { requireUser } from "@repo/auth/server";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Students" };

export default async function StudentsPage() {
  const user = await requireUser();
  const [students, structure] = await Promise.all([
    loadAll<S["StudentOut"]>("/students"),
    load<S["Structure"]>("/academic"),
  ]);
  return (
    <>
      <PageHeader
        title="Students"
        description="Student records are kept by faculty. Students do not sign in."
        actions={
          user.permissions.includes("students:manage") ? (
            <AddStudentAction structure={structure} />
          ) : null
        }
      />
      <Card>
        <StudentsTable rows={students} />
      </Card>
    </>
  );
}
