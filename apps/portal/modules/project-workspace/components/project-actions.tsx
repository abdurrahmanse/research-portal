import type { S } from "@/lib/api";
import { GenerateDocumentAction } from "@/modules/certificates";
import { UploadDocumentAction } from "@/modules/documents";
import { SchedulePresentationAction } from "@/modules/presentations";
import { AddReportAction } from "@/modules/progress";
import { NewProposalAction } from "@/modules/proposals";
import { AddPublicationAction } from "@/modules/publications";
import { AssignSupervisorAction, ChangeStatusAction } from "@/modules/research";
import { UpdateThesisAction } from "@/modules/thesis";

/** The primary action of the open tab, for users who may perform it. */
export function ProjectActions({
  tab,
  project,
  committees,
  canIssue,
}: {
  tab: string;
  project: S["ProjectDetail"];
  committees: S["CommitteeOut"][];
  canIssue: boolean;
}) {
  const { id, title, can_edit: edit, can_manage: manage } = project;
  switch (tab) {
    case "workflow":
      return manage && project.status !== "COMPLETED" ? (
        <ChangeStatusAction projectId={id} />
      ) : null;
    case "people":
      return manage ? <AssignSupervisorAction projectId={id} /> : null;
    case "documents":
      return edit ? <UploadDocumentAction projectId={id} /> : null;
    case "proposals":
      return edit ? <NewProposalAction projectId={id} title={title} /> : null;
    case "presentations":
      return manage ? (
        <SchedulePresentationAction projectId={id} committees={committees} />
      ) : null;
    case "progress":
      return edit ? <AddReportAction projectId={id} /> : null;
    case "thesis":
      return edit ? <UpdateThesisAction projectId={id} title={title} /> : null;
    case "publications":
      return edit ? <AddPublicationAction projectId={id} /> : null;
    case "certificates":
      return edit || canIssue ? (
        <GenerateDocumentAction
          projectId={id}
          students={project.students}
          canIssueCertificate={canIssue}
        />
      ) : null;
    default:
      return null;
  }
}
