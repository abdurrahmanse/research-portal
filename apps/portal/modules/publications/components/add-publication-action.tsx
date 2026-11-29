import { Action, options } from "@/modules/shared";

export function AddPublicationAction({ projectId }: { projectId: string }) {
  return (
    <Action
      label="Add publication"
      variant="primary"
      title="Add a publication"
      description="The portal records publications; it does not submit them."
      path="/publications"
      fixed={{ project_id: projectId }}
      success="Publication added."
      fields={[
        { name: "title", label: "Title" },
        { name: "authors", label: "Authors, in order" },
        { name: "venue", label: "Journal or conference" },
        {
          name: "venue_type",
          label: "Venue type",
          type: "select",
          options: options(["JOURNAL", "CONFERENCE"]),
        },
        {
          name: "status",
          label: "Status",
          type: "select",
          options: options([
            "DRAFT",
            "SUBMITTED",
            "UNDER_REVIEW",
            "ACCEPTED",
            "PUBLISHED",
            "REJECTED",
          ]),
        },
        { name: "doi", label: "DOI", optional: true },
        {
          name: "published_on",
          label: "Publication date",
          type: "date",
          optional: true,
        },
      ]}
    />
  );
}
