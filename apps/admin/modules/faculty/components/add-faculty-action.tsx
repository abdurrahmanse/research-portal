import type { S } from "@/lib/api";
import { Action } from "@/modules/shared";

export function AddFacultyAction({
  departments,
}: {
  departments: S["DepartmentOut"][];
}) {
  return (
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
          options: departments.map((d) => ({ value: d.id, label: d.name })),
        },
      ]}
    />
  );
}
