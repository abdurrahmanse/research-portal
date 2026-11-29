import { loadAll, type S } from "@/lib/api";
import { IssuedTable } from "@/modules/certificates";
import { DocumentTable } from "@/modules/documents";
import { PresentationTable } from "@/modules/presentations";
import { ProgressTable } from "@/modules/progress";
import { ProposalTable } from "@/modules/proposals";
import { PublicationTable } from "@/modules/publications";
import {
  SupervisionTable,
  TeamTable,
  Timeline,
  Workflow,
} from "@/modules/research";
import { DecisionTable } from "@/modules/reviews";
import { ThesisTable } from "@/modules/thesis";

export async function ProjectContent({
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
  const records = <T,>(path: string) =>
    loadAll<T>(path, { project_id: project.id });

  switch (tab) {
    case "people":
      return (
        <div className="grid gap-5">
          <TeamTable rows={project.students} />
          <section>
            <h2 className="mb-2 font-semibold">Supervision history</h2>
            <SupervisionTable rows={project.supervision} />
          </section>
        </div>
      );
    case "documents":
      return (
        <DocumentTable
          showProject={false}
          rows={await records<S["DocumentOut"]>("/documents")}
        />
      );
    case "proposals":
      return (
        <ProposalTable
          showProject={false}
          rows={await records<S["ProposalOut"]>("/proposals")}
        />
      );
    case "decisions":
      return (
        <DecisionTable
          showProject={false}
          rows={await records<S["DecisionOut"]>("/reviews")}
        />
      );
    case "presentations":
      return (
        <PresentationTable
          showProject={false}
          canRecord={project.can_manage}
          rows={await records<S["PresentationOut"]>("/presentations")}
        />
      );
    case "progress":
      return (
        <ProgressTable
          showProject={false}
          rows={await records<S["ReportOut"]>("/progress-reports")}
        />
      );
    case "thesis":
      return (
        <ThesisTable
          showProject={false}
          rows={await records<S["ThesisOut"]>("/theses")}
        />
      );
    case "publications":
      return (
        <PublicationTable
          showProject={false}
          rows={await records<S["PublicationOut"]>("/publications")}
        />
      );
    case "certificates":
      return (
        <IssuedTable
          showProject={false}
          canRevoke={canIssue}
          rows={await records<S["IssuedOut"]>("/certificates")}
        />
      );
    case "timeline":
      return <Timeline events={project.timeline} />;
    default:
      return <Workflow project={project} committees={committees} />;
  }
}
