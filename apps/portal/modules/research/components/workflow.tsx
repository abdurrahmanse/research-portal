import type { S } from "@/lib/api";
import { Action } from "@/modules/shared";
import { Status } from "@repo/ui/status";
import { humanize } from "@repo/utils";

export function Workflow({
  project,
  committees,
}: {
  project: S["ProjectDetail"];
  committees: S["CommitteeOut"][];
}) {
  // A chair who is not departmental staff must name their own committee.
  const departmental = project.decides_for_department;
  const choices = committees.filter(
    (c) => departmental || project.decision_committees.includes(c.id),
  );
  return (
    <ol className="grid gap-2">
      {project.stages.map((stage) => (
        <li
          key={stage.id}
          className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-border/30 p-3"
        >
          <div>
            <p className="font-semibold">
              {stage.position}. {stage.name}
            </p>
            <p className="text-xs text-muted">
              {humanize(stage.stage_type)}
              {stage.required_document
                ? ` · needs ${humanize(stage.required_document).toLowerCase()} document`
                : ""}
              {stage.attempt > 1 ? ` · attempt ${stage.attempt}` : ""}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Status value={stage.status} />
            {project.status === "ACTIVE" &&
            project.can_edit &&
            (stage.status === "OPEN" ||
              stage.status === "REVISION_REQUIRED") ? (
              <Action
                label="Submit for review"
                variant="primary"
                title={`Submit: ${stage.name}`}
                description="The stage moves to review. Required documents must already be uploaded."
                path={`/projects/${project.id}/stages/${stage.id}/submission`}
                success="Stage submitted."
              />
            ) : null}
            {project.can_decide && stage.status === "SUBMITTED" ? (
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
                    options: [
                      "APPROVED",
                      "CONDITIONAL",
                      "REVISION_REQUIRED",
                      "REJECTED",
                    ].map((v) => ({ value: v, label: humanize(v) })),
                  },
                  {
                    name: "committee_id",
                    label: "Committee",
                    type: "select",
                    optional: departmental,
                    options: choices.map((c) => ({
                      value: c.id,
                      label: c.name,
                    })),
                    hint: "Only a committee assigned to this research is accepted.",
                  },
                  {
                    name: "decided_by",
                    label: "Decided by",
                    hint: "The committee or officer who made the decision.",
                  },
                  {
                    name: "resolution_no",
                    label: "Resolution number",
                    optional: true,
                  },
                  { name: "comment", label: "Comment", type: "textarea" },
                ]}
              />
            ) : null}
            {project.status === "ACTIVE" &&
            departmental &&
            stage.status === "REJECTED" ? (
              <Action
                label="Reopen stage"
                title={`Reopen: ${stage.name}`}
                description="The rejection stays on record. The stage can then be submitted again."
                path={`/projects/${project.id}/stages/${stage.id}/reopening`}
                success="Stage reopened."
                fields={[{ name: "reason", label: "Reason", type: "textarea" }]}
              />
            ) : null}
          </div>
        </li>
      ))}
    </ol>
  );
}
