import type { S } from "@/lib/api";
import { Card } from "@repo/ui/card";
import { AddMemberAction } from "./add-member-action";
import { MemberList } from "./member-list";

export function CommitteeCard({
  committee,
  canManage,
}: {
  committee: S["CommitteeOut"];
  canManage: boolean;
}) {
  return (
    <Card title={committee.name}>
      <p className="mb-2 text-xs text-muted">
        {committee.kind} · {committee.department ?? "University"} ·{" "}
        {committee.project_count} research assigned
      </p>
      <MemberList members={committee.members} />
      {canManage ? (
        <div className="mt-3">
          <AddMemberAction
            committeeId={committee.id}
            committeeName={committee.name}
          />
        </div>
      ) : null}
    </Card>
  );
}
