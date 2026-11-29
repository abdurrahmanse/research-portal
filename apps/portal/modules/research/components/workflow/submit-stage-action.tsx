import type { S } from "@/lib/api";
import { Action } from "@/modules/shared";

export function SubmitStageAction({
  projectId,
  stage,
}: {
  projectId: string;
  stage: S["StageOut"];
}) {
  return (
    <Action
      label="Submit for review"
      variant="primary"
      title={`Submit: ${stage.name}`}
      description="The stage moves to review. Required documents must already be uploaded."
      path={`/projects/${projectId}/stages/${stage.id}/submission`}
      success="Stage submitted."
    />
  );
}
