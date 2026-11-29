import { load, type S } from "@/lib/api";
import { Action } from "@/modules/shared";
import { requirePermission } from "@repo/auth/server";
import { Card, DataTable, PageHeader } from "@repo/ui/data-display";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Faculty" };

export default async function FacultyPage() {
  await requirePermission("faculty:manage");
  const [faculty, structure] = await Promise.all([
    load<S["Page_FacultyOut_"]>("/faculty?limit=100"),
    load<S["Structure"]>("/academic"),
  ]);
  return (
    <>
      <PageHeader
        title="Faculty"
        description={
          faculty.next_cursor ? "Showing the newest 100." : undefined
        }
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
      </Card>
    </>
  );
}
