import { load, type S } from "@/lib/api";
import { Action } from "@/modules/shared";
import { requirePermission } from "@repo/auth/server";
import { Card } from "@repo/ui/card";
import { DataTable } from "@repo/ui/data-display";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = { title: "Faculty" };

export default async function FacultyPage({
  searchParams,
}: {
  searchParams: Promise<{ cursor?: string }>;
}) {
  await requirePermission("faculty:manage");
  const { cursor } = await searchParams;
  const [faculty, structure] = await Promise.all([
    load<S["Page_FacultyOut_"]>(
      `/faculty?limit=50${cursor ? `&cursor=${encodeURIComponent(cursor)}` : ""}`,
    ),
    load<S["Structure"]>("/academic"),
  ]);
  return (
    <>
      <PageHeader
        title="Faculty"
        actions={
          <Action
            label="Add faculty"
            variant="primary"
            title="Add a faculty profile"
            description="A profile is separate from a sign-in account."
            path="/faculty"
            success="Faculty profile added."
            fields={[
              { name: "name", label: "Name" },
              { name: "email", label: "Email" },
              { name: "designation", label: "Designation" },
              {
                name: "department_id",
                label: "Department",
                type: "select",
                options: structure.departments.map((d) => ({
                  value: d.id,
                  label: d.name,
                })),
              },
            ]}
          />
        }
      />
      <Card>
        <DataTable
          empty="No faculty"
          rows={faculty.items}
          rowKey={(f) => f.id}
          columns={[
            {
              header: "Name",
              cell: (f) => <span className="font-semibold">{f.name}</span>,
            },
            { header: "Designation", cell: (f) => f.designation },
            { header: "Department", cell: (f) => f.department },
            { header: "Email", cell: (f) => f.email },
            {
              header: "Type",
              cell: (f) => (f.is_external ? "External" : "Internal"),
            },
          ]}
        />
        {faculty.next_cursor ? (
          <Link
            className="mt-3 inline-block text-primary underline"
            href={`/faculty?cursor=${encodeURIComponent(faculty.next_cursor)}`}
          >
            Next page
          </Link>
        ) : null}
      </Card>
    </>
  );
}
