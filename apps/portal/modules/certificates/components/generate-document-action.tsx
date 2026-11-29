import type { S } from "@/lib/api";
import { Action, options } from "@/modules/shared";

const LETTERS = [
  "ENROLLMENT_LETTER",
  "SUPERVISOR_APPLICATION",
  "EXTENSION_APPLICATION",
];

export function GenerateDocumentAction({
  projectId,
  students,
  canIssueCertificate,
}: {
  projectId: string;
  students: S["StudentRef"][];
  canIssueCertificate: boolean;
}) {
  return (
    <Action
      label="Generate document"
      variant="primary"
      title="Generate an application or certificate"
      description="A certificate needs completed, verified research and issuing authority."
      path="/certificates"
      fixed={{ project_id: projectId }}
      success="Document generated."
      fields={[
        {
          name: "student_id",
          label: "Student",
          type: "select",
          options: students.map((s) => ({
            value: s.id,
            label: `${s.student_no} ${s.name}`,
          })),
        },
        {
          name: "kind",
          label: "Document",
          type: "select",
          options: options(
            canIssueCertificate
              ? ["COMPLETION_CERTIFICATE", ...LETTERS]
              : LETTERS,
          ),
        },
      ]}
    />
  );
}
