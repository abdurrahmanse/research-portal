import { Action, options } from "@/modules/shared";

export function ChangeStatusAction({ projectId }: { projectId: string }) {
  return (
    <Action
      label="Change status"
      title="Change project status"
      description="The reason appears in the timeline."
      path={`/projects/${projectId}/status`}
      success="Status changed."
      fields={[
        {
          name: "status",
          label: "Status",
          type: "select",
          options: options(["ACTIVE", "ON_HOLD", "DISCONTINUED"]),
        },
        { name: "reason", label: "Reason", type: "textarea" },
      ]}
    />
  );
}
