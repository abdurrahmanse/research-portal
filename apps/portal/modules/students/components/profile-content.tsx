import { loadAll, type S } from "@/lib/api";
import { IssuedTable } from "@/modules/certificates";
import { DocumentTable } from "@/modules/documents";
import { PresentationTable } from "@/modules/presentations";
import { ProgressTable } from "@/modules/progress";
import { ProposalTable } from "@/modules/proposals";
import { PublicationTable } from "@/modules/publications";
import { DecisionTable } from "@/modules/reviews";
import { ThesisTable } from "@/modules/thesis";
import { ProfileOverview } from "./profile-overview";
import { ProfileTimeline } from "./profile-timeline";

export const PROFILE_TABS: [string, string][] = [
  ["overview", "Overview"],
  ["timeline", "Timeline"],
  ["proposals", "Proposals"],
  ["decisions", "Committee decisions"],
  ["presentations", "Presentations"],
  ["progress", "Progress"],
  ["documents", "Documents"],
  ["thesis", "Thesis"],
  ["publications", "Publications"],
  ["certificates", "Applications & certificates"],
];

export async function ProfileContent({
  tab,
  student,
  projects,
}: {
  tab: string;
  student: S["StudentOut"];
  projects: S["ProjectRow"][];
}) {
  const records = <T,>(path: string) =>
    loadAll<T>(path, { student_id: student.id });

  switch (tab) {
    case "timeline":
      return <ProfileTimeline projects={projects} />;
    case "proposals":
      return (
        <ProposalTable rows={await records<S["ProposalOut"]>("/proposals")} />
      );
    case "decisions":
      return (
        <DecisionTable rows={await records<S["DecisionOut"]>("/reviews")} />
      );
    case "presentations":
      return (
        <PresentationTable
          rows={await records<S["PresentationOut"]>("/presentations")}
        />
      );
    case "progress":
      return (
        <ProgressTable
          rows={await records<S["ReportOut"]>("/progress-reports")}
        />
      );
    case "documents":
      return (
        <DocumentTable rows={await records<S["DocumentOut"]>("/documents")} />
      );
    case "thesis":
      return <ThesisTable rows={await records<S["ThesisOut"]>("/theses")} />;
    case "publications":
      return (
        <PublicationTable
          rows={await records<S["PublicationOut"]>("/publications")}
        />
      );
    case "certificates":
      return (
        <IssuedTable rows={await records<S["IssuedOut"]>("/certificates")} />
      );
    default:
      return <ProfileOverview student={student} projects={projects} />;
  }
}
