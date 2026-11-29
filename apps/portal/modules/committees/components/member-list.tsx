import type { S } from "@/lib/api";
import { humanize } from "@repo/utils";

export function MemberList({ members }: { members: S["MemberOut"][] }) {
  return (
    <ul className="text-sm">
      {members.map((member) => (
        <li
          key={`${member.faculty_id}-${member.started_on}`}
          className="flex justify-between gap-2 py-0.5"
        >
          <span>{member.name}</span>
          <span className="text-muted">
            {humanize(member.role)}
            {member.ended_on ? ` (until ${member.ended_on})` : ""}
          </span>
        </li>
      ))}
    </ul>
  );
}
