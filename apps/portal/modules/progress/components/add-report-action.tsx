import { Action } from "@/modules/shared";

export function AddReportAction({ projectId }: { projectId: string }) {
  return (
    <Action
      label="Add report"
      variant="primary"
      title="Add a progress report"
      description="Reports are kept as history."
      path="/progress-reports"
      fixed={{ project_id: projectId }}
      success="Report added."
      fields={[
        { name: "period", label: "Period" },
        { name: "percent", label: "Percent complete", type: "number" },
        { name: "summary", label: "Summary", type: "textarea" },
        {
          name: "feedback",
          label: "Supervisor feedback",
          type: "textarea",
          optional: true,
        },
      ]}
    />
  );
}
