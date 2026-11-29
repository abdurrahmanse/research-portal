import type { S } from "@/lib/api";
import { Action } from "@/modules/shared";

export function NewCommitteeAction({
  departments,
}: {
  departments: S["DepartmentOut"][];
}) {
  return (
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
          options: departments.map((d) => ({ value: d.id, label: d.name })),
        },
      ]}
    />
  );
}
