import type { S } from "@/lib/api";
import { DecisionAction } from "./decision-action";
import { ReopenStageAction } from "./reopen-stage-action";
import { SubmitStageAction } from "./submit-stage-action";

const SUBMITTABLE = ["OPEN", "REVISION_REQUIRED"];

/** Shows what the API says this user may do. The API checks it again. */
export function StageActions({
  stage,
  project,
  committees,
}: {
  stage: S["StageOut"];
  project: S["ProjectDetail"];
  committees: S["CommitteeOut"][];
}) {
  const active = project.status === "ACTIVE";
  return (
    <>
      {active && project.can_edit && SUBMITTABLE.includes(stage.status) ? (
        <SubmitStageAction projectId={project.id} stage={stage} />
      ) : null}
      {project.can_decide && stage.status === "SUBMITTED" ? (
        <DecisionAction
          project={project}
          stage={stage}
          committees={committees}
        />
      ) : null}
      {active &&
      project.decides_for_department &&
      stage.status === "REJECTED" ? (
        <ReopenStageAction projectId={project.id} stage={stage} />
      ) : null}
    </>
  );
}
