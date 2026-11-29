import { Action, options } from "@/modules/shared";

const KINDS = [
  "PROPOSAL",
  "PRESENTATION",
  "PROGRESS_REPORT",
  "THESIS",
  "SIMILARITY_REPORT",
  "PAPER",
  "MINUTES",
  "OTHER",
];

export function UploadDocumentAction({ projectId }: { projectId: string }) {
  return (
    <Action
      label="Upload document"
      variant="primary"
      title="Upload a document"
      description="Same type and title adds a new version. PDF, DOCX or PPTX up to 20 MB."
      path="/documents"
      multipart
      fixed={{ project_id: projectId }}
      success="Document uploaded."
      fields={[
        {
          name: "kind",
          label: "Type",
          type: "select",
          options: options(KINDS),
        },
        { name: "title", label: "Title" },
        { name: "file", label: "File", type: "file" },
      ]}
    />
  );
}
