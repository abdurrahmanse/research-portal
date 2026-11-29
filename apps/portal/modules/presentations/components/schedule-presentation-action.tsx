import type { S } from "@/lib/api";
import { Action, options } from "@/modules/shared";

export function SchedulePresentationAction({
  projectId,
  committees,
}: {
  projectId: string;
  committees: S["CommitteeOut"][];
}) {
  return (
    <Action
      label="Schedule"
      variant="primary"
      title="Schedule a presentation"
      description="Assigning a committee gives its members access to this research."
      path="/presentations"
      fixed={{ project_id: projectId }}
      success="Presentation scheduled."
      fields={[
        {
          name: "kind",
          label: "Type",
          type: "select",
          options: options([
            "PROPOSAL",
            "PROGRESS",
            "PRE_DEFENSE",
            "FINAL_DEFENSE",
          ]),
        },
        {
          name: "scheduled_at",
          label: "Date and time (UTC)",
          type: "datetime",
        },
        { name: "venue", label: "Venue" },
        {
          name: "committee_id",
          label: "Committee",
          type: "select",
          optional: true,
          options: committees.map((c) => ({ value: c.id, label: c.name })),
        },
      ]}
    />
  );
}
