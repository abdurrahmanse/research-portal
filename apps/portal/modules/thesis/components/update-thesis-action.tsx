import { Action, options } from "@/modules/shared";

export function UpdateThesisAction({
  projectId,
  title,
}: {
  projectId: string;
  title: string;
}) {
  return (
    <Action
      label="Update thesis"
      variant="primary"
      title="Thesis record"
      description="Only departmental staff who do not supervise it can mark a thesis as passed."
      path="/theses"
      method="PUT"
      fixed={{ project_id: projectId }}
      success="Thesis saved."
      fields={[
        { name: "title", label: "Title", defaultValue: title },
        {
          name: "status",
          label: "Status",
          type: "select",
          options: options([
            "DRAFT",
            "SUBMITTED",
            "UNDER_EXAMINATION",
            "CORRECTIONS",
            "PASSED",
          ]),
        },
        {
          name: "similarity_percent",
          label: "Similarity percent",
          type: "number",
          optional: true,
        },
        {
          name: "defense_on",
          label: "Defense date",
          type: "date",
          optional: true,
        },
      ]}
    />
  );
}
