import type { S } from "@/lib/api";
import { StageRow } from "./stage-row";

export function Workflow({
  project,
  committees,
}: {
  project: S["ProjectDetail"];
  committees: S["CommitteeOut"][];
}) {
  return (
    <ol className="grid gap-2">
      {project.stages.map((stage) => (
        <StageRow
          key={stage.id}
          stage={stage}
          project={project}
          committees={committees}
        />
      ))}
    </ol>
  );
}
