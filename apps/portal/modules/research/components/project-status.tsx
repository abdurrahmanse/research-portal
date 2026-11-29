import type { S } from "@/lib/api";
import { Status } from "@repo/ui/status";

/** Status, plus whether an imported record has been verified. */
export function ProjectStatus({ project }: { project: S["ProjectRow"] }) {
  return (
    <div className="flex flex-wrap gap-1">
      <Status value={project.status} />
      {project.source === "LEGACY" ? (
        <Status value={project.verified ? "LEGACY" : "UNVERIFIED"} />
      ) : null}
    </div>
  );
}
