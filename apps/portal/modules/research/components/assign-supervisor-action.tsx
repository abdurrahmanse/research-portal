import { Action, options } from "@/modules/shared";

export function AssignSupervisorAction({ projectId }: { projectId: string }) {
  return (
    <Action
      label="Assign supervisor"
      variant="primary"
      title="Assign a supervisor"
      description="A new main supervisor ends the current one; history is kept."
      path={`/projects/${projectId}/supervisors`}
      success="Supervisor assigned."
      fields={[
        {
          name: "faculty_id",
          label: "Teacher",
          type: "lookup",
          lookup: "faculty",
        },
        {
          name: "role",
          label: "Role",
          type: "select",
          options: options(["SUPERVISOR", "CO_SUPERVISOR"]),
        },
      ]}
    />
  );
}
