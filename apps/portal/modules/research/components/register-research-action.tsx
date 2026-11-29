import type { S } from "@/lib/api";
import { Action } from "@/modules/shared";

export function RegisterResearchAction({
  structure,
}: {
  structure: S["Structure"];
}) {
  return (
    <Action
      label="Register research"
      variant="primary"
      title="Register a research project"
      description="The program's current workflow template is attached."
      path="/projects"
      success="Research registered."
      fields={[
        { name: "title", label: "Title" },
        {
          name: "abstract",
          label: "Abstract",
          type: "textarea",
          optional: true,
        },
        {
          name: "program_id",
          label: "Program",
          type: "select",
          options: structure.programs.map((p) => ({
            value: p.id,
            label: p.name,
          })),
        },
        {
          name: "enrollment_ids",
          label: "Students",
          type: "lookups",
          lookup: "students",
          hint: "Choose the program first.",
        },
        {
          name: "supervisor_id",
          label: "Supervisor",
          type: "lookup",
          lookup: "faculty",
        },
      ]}
    />
  );
}
