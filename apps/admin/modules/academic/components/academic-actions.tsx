import type { S } from "@/lib/api";
import { Action } from "@/modules/shared";
import { humanize } from "@repo/utils";

export function AcademicActions({
  departments,
}: {
  departments: S["DepartmentOut"][];
}) {
  return (
    <>
      <Action
        label="Add department"
        title="Add a department"
        description="Codes must be unique."
        path="/academic/departments"
        success="Department added."
        fields={[
          { name: "code", label: "Code" },
          { name: "name", label: "Name" },
        ]}
      />
      <Action
        label="Add program"
        variant="primary"
        title="Add a program"
        description="The level selects the workflow template."
        path="/academic/programs"
        success="Program added."
        fields={[
          {
            name: "department_id",
            label: "Department",
            type: "select",
            options: departments.map((d) => ({ value: d.id, label: d.name })),
          },
          { name: "code", label: "Code" },
          { name: "name", label: "Name" },
          {
            name: "level",
            label: "Level",
            type: "select",
            options: ["BACHELOR", "MASTER", "MPHIL", "PHD"].map((v) => ({
              value: v,
              label: humanize(v),
            })),
          },
        ]}
      />
    </>
  );
}
