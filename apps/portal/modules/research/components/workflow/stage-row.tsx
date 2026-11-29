import type { S } from "@/lib/api";
import { Status } from "@repo/ui/status";
import { humanize } from "@repo/utils";
import { StageActions } from "./stage-actions";

export function StageRow({
  stage,
  project,
  committees,
}: {
  stage: S["StageOut"];
  project: S["ProjectDetail"];
  committees: S["CommitteeOut"][];
}) {
  const details = [
    humanize(stage.stage_type),
    stage.required_document
      ? `needs ${humanize(stage.required_document).toLowerCase()} document`
      : "",
    stage.attempt > 1 ? `attempt ${stage.attempt}` : "",
  ];
  return (
    <li className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border/30 p-3">
      <div>
        <p className="font-semibold">
          {stage.position}. {stage.name}
        </p>
        <p className="text-xs text-muted">
          {details.filter(Boolean).join(" · ")}
        </p>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        <Status value={stage.status} />
        <StageActions stage={stage} project={project} committees={committees} />
      </div>
    </li>
  );
}
