import type { S } from "@/lib/api";
import { Action } from "@/modules/shared";

export function AddStudentAction({ structure }: { structure: S["Structure"] }) {
  return (
    <Action
      label="Add student"
      variant="primary"
      title="Add a student"
      description="Creates the profile and the first enrollment."
      path="/students"
      success="Student added."
      fields={[
        { name: "name", label: "Full name" },
        {
          name: "student_no",
          label: "Student ID",
          hint: "Letters, digits and hyphens.",
        },
        { name: "email", label: "Email", optional: true },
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
          name: "session_id",
          label: "Session",
          type: "select",
          options: structure.sessions.map((s) => ({
            value: s.id,
            label: s.name,
          })),
        },
      ]}
    />
  );
}
