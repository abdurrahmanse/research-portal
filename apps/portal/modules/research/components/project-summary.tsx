import type { S } from "@/lib/api";
import { Card } from "@repo/ui/card";
import { formatDate } from "@repo/utils";
import { ProjectStatus } from "./project-status";

export function ProjectSummary({ project }: { project: S["ProjectDetail"] }) {
  return (
    <Card className="mb-4">
      <div className="flex flex-wrap items-center gap-3 text-sm">
        <ProjectStatus project={project} />
        <span>
          Supervisor: <strong>{project.supervisor ?? "No record"}</strong>
        </span>
        <span>Students: {project.students.map((s) => s.name).join(", ")}</span>
        <span>Started {formatDate(project.started_on)}</span>
        {project.completed_on ? (
          <span>Completed {formatDate(project.completed_on)}</span>
        ) : null}
      </div>
      <p className="mt-2 max-w-3xl text-sm text-muted">{project.abstract}</p>
    </Card>
  );
}
