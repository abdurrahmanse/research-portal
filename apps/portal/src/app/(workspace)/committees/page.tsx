import { load, type S } from "@/lib/api";
import { Action } from "@/modules/shared";
import { requireUser } from "@repo/auth/server";
import { Card, PageHeader } from "@repo/ui/data-display";
import { humanize } from "@repo/utils";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Committees" };

export default async function CommitteesPage() {
  const user = await requireUser();
  const manage = user.permissions.includes("committees:manage");
  const [committees, faculty, structure] = await Promise.all([
    load<S["CommitteeOut"][]>("/committees"),
    load<S["Page_FacultyOut_"]>("/faculty", { limit: 100 }),
    load<S["Structure"]>("/academic"),
  ]);
  return (
    <>
      <PageHeader
        title="Committees"
        description="Names, sequence and authority of ACPC and RAC are placeholders until the university confirms them."
        actions={
          manage ? (
            <Action
              label="New committee"
              variant="primary"
              title="Create a committee"
              description="Membership alone gives no access to research."
              path="/committees"
              success="Committee created."
              fields={[
                { name: "name", label: "Name" },
                { name: "kind", label: "Type" },
                {
                  name: "department_id",
                  label: "Department",
                  type: "select",
                  optional: true,
                  options: structure.departments.map((d) => ({
                    value: d.id,
                    label: d.name,
                  })),
                },
              ]}
            />
          ) : null
        }
      />
      <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
        {committees.map((committee) => (
          <Card key={committee.id} title={committee.name}>
            <p className="mb-2 text-xs text-muted">
              {committee.kind} · {committee.department ?? "University"} ·{" "}
              {committee.project_count} research assigned
            </p>
            <ul className="text-sm">
              {committee.members.map((member) => (
                <li
                  key={`${member.faculty_id}-${member.started_on}`}
                  className="flex justify-between gap-2 py-0.5"
                >
                  <span>{member.name}</span>
                  <span className="text-muted">
                    {humanize(member.role)}
                    {member.ended_on ? ` (until ${member.ended_on})` : ""}
                  </span>
                </li>
              ))}
            </ul>
            {manage ? (
              <div className="mt-3">
                <Action
                  label="Add member"
                  title={`Add a member to ${committee.name}`}
                  description="Past membership stays on record."
                  path={`/committees/${committee.id}/members`}
                  success="Member added."
                  fields={[
                    {
                      name: "faculty_id",
                      label: "Teacher",
                      type: "select",
                      options: faculty.items.map((f) => ({
                        value: f.id,
                        label: f.name,
                      })),
                    },
                    {
                      name: "role",
                      label: "Role",
                      type: "select",
                      options: [
                        { value: "MEMBER", label: "Member" },
                        { value: "CHAIR", label: "Chair" },
                      ],
                    },
                  ]}
                />
              </div>
            ) : null}
          </Card>
        ))}
      </div>
    </>
  );
}
