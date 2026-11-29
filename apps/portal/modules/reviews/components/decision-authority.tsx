import type { S } from "@/lib/api";
import { humanize } from "@repo/utils";

/** Who decided, who entered it, and the committee as it was then. */
export function DecisionAuthority({
  decision,
}: {
  decision: S["DecisionOut"];
}) {
  return (
    <>
      {decision.decided_by}
      <span className="block text-xs text-muted">
        {decision.resolution_no ?? "No resolution number"} · entered by{" "}
        {decision.recorded_by}
      </span>
      {decision.roster.length ? (
        <details className="text-xs">
          <summary className="cursor-pointer text-primary">
            Members at the time
          </summary>
          {decision.roster.map((member) => (
            <span key={member.name} className="block">
              {member.name} ({humanize(member.role)})
            </span>
          ))}
        </details>
      ) : null}
    </>
  );
}
