import { Action } from "@/modules/shared";

export function NewProposalAction({
  projectId,
  title,
}: {
  projectId: string;
  title: string;
}) {
  return (
    <Action
      label="New revision"
      variant="primary"
      title="Submit a proposal revision"
      description="Earlier revisions are kept."
      path="/proposals"
      fixed={{ project_id: projectId }}
      success="Proposal saved."
      fields={[
        { name: "title", label: "Title", defaultValue: title },
        { name: "summary", label: "Summary", type: "textarea" },
      ]}
    />
  );
}
