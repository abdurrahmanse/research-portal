import { load, loadAll, type S } from "@/lib/api";
import { AddFacultyAction, FacultyTable } from "@/modules/faculty";
import { requirePermission } from "@repo/auth/server";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Faculty" };

export default async function FacultyPage() {
  await requirePermission("faculty:manage");
  const [faculty, structure] = await Promise.all([
    loadAll<S["FacultyOut"]>("/faculty"),
    load<S["Structure"]>("/academic"),
  ]);
  return (
    <>
      <PageHeader
        title="Faculty"
        actions={<AddFacultyAction departments={structure.departments} />}
      />
      <Card>
        <FacultyTable rows={faculty} />
      </Card>
    </>
  );
}
