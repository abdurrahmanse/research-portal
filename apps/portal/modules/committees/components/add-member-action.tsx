import { Action, options } from "@/modules/shared";

export function AddMemberAction({
  committeeId,
  committeeName,
}: {
  committeeId: string;
  committeeName: string;
}) {
  return (
    <Action
      label="Add member"
      title={`Add a member to ${committeeName}`}
      description="Past membership stays on record."
      path={`/committees/${committeeId}/members`}
      success="Member added."
      fields={[
        {
          name: "faculty_id",
          label: "Teacher",
          type: "lookup",
          lookup: "faculty",
        },
        {
          name: "role",
          label: "Role",
          type: "select",
          options: options(["MEMBER", "CHAIR"]),
        },
      ]}
    />
  );
}
