import type { S } from "@/lib/api";
import { Action } from "@/modules/shared";

export function ReopenStageAction({
  projectId,
  stage,
}: {
  projectId: string;
  stage: S["StageOut"];
}) {
  return (
    <Action
      label="Reopen stage"
      title={`Reopen: ${stage.name}`}
      description="The rejection stays on record. The stage can then be submitted again."
      path={`/projects/${projectId}/stages/${stage.id}/reopening`}
      success="Stage reopened."
      fields={[{ name: "reason", label: "Reason", type: "textarea" }]}
    />
  );
}
