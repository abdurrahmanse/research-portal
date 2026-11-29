import type { S } from "@/lib/api";
import { Action, options } from "@/modules/shared";

export function DecisionAction({
  project,
  stage,
  committees,
}: {
  project: S["ProjectDetail"];
  stage: S["StageOut"];
  committees: S["CommitteeOut"][];
}) {
  // A chair who is not departmental staff must name their own committee.
  const departmental = project.decides_for_department;
  const choices = committees.filter(
    (c) => departmental || project.decision_committees.includes(c.id),
  );
  return (
    <Action
      label="Record decision"
      variant="primary"
      title={`Decision: ${stage.name}`}
      description="Who decided and who entered it are stored separately."
      path="/reviews"
      success="Decision recorded."
      fixed={{ project_id: project.id, stage_id: stage.id }}
      fields={[
        {
          name: "outcome",
          label: "Outcome",
          type: "select",
          options: options([
            "APPROVED",
            "CONDITIONAL",
            "REVISION_REQUIRED",
            "REJECTED",
          ]),
        },
        {
          name: "committee_id",
          label: "Committee",
          type: "select",
          optional: departmental,
          options: choices.map((c) => ({ value: c.id, label: c.name })),
          hint: "Only a committee assigned to this research is accepted.",
        },
        {
          name: "decided_by",
          label: "Decided by",
          hint: "The committee or officer who made the decision.",
        },
        { name: "resolution_no", label: "Resolution number", optional: true },
        { name: "comment", label: "Comment", type: "textarea" },
      ]}
    />
  );
}
