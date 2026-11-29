import { load, type S, type SearchParams } from "@/lib/api";
import {
  DecisionTable,
  DocumentTable,
  IssuedTable,
  PresentationTable,
  ProgressTable,
  ProposalTable,
  PublicationTable,
  ThesisTable,
} from "@/modules/records";
import { Timeline, Workflow } from "@/modules/research";
import { Action, Tabs } from "@/modules/shared";
import { requireUser } from "@repo/auth/server";
import { Card, DataTable, PageHeader } from "@repo/ui/data-display";
import { Status } from "@repo/ui/status";
import { formatDate, humanize } from "@repo/utils";
import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = { title: "Research project" };

const TABS: [string, string][] = [
  ["workflow", "Workflow"],
  ["people", "People"],
  ["documents", "Documents"],
  ["proposals", "Proposals"],
  ["decisions", "Decisions"],
  ["presentations", "Presentations"],
  ["progress", "Progress"],
  ["thesis", "Thesis"],
  ["publications", "Publications"],
  ["certificates", "Certificates"],
  ["timeline", "Timeline"],
];
const options = (values: string[]) =>
  values.map((v) => ({ value: v, label: humanize(v) }));

export default async function ProjectPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: SearchParams;
}) {
  const user = await requireUser();
  const { id } = await params;
  const tab = (await searchParams).tab ?? "workflow";
  const project = await load<S["ProjectDetail"]>(`/projects/${id}`);
  const [committees, faculty] = await Promise.all([
    load<S["CommitteeOut"][]>("/committees"),
    load<S["Page_FacultyOut_"]>("/faculty", { limit: 100 }),
  ]);
  const records = async <T,>(path: string) =>
    (await load<{ items: T[] }>(path, { project_id: id, limit: 100 })).items;
  const fixed = { project_id: id };
  const issue = user.permissions.includes("certificates:issue");

  async function content() {
    switch (tab) {
      case "people":
        return (
          <>
            <DataTable
              empty="No students"
              rows={project.students}
              rowKey={(s) => s.id}
              columns={[
                {
                  header: "Student ID",
                  cell: (s) => (
                    <span className="font-mono">{s.student_no}</span>
                  ),
                },
                {
                  header: "Student",
                  cell: (s) => (
                    <Link
                      href={`/students/${s.id}`}
                      className="text-primary underline"
                    >
                      {s.name}
                    </Link>
                  ),
                },
              ]}
            />
            <h2 className="mt-5 mb-2 font-semibold">Supervision history</h2>
            <DataTable
              empty="No supervision"
              rows={project.supervision}
              rowKey={(s) => `${s.faculty_id}-${s.role}-${s.started_on}`}
              columns={[
                { header: "Teacher", cell: (s) => s.name },
                { header: "Role", cell: (s) => humanize(s.role) },
                { header: "From", cell: (s) => formatDate(s.started_on) },
                {
                  header: "To",
                  cell: (s) =>
                    s.ended_on ? formatDate(s.ended_on) : "Present",
                },
              ]}
            />
          </>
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
            canRevoke={issue}
            rows={await records<S["IssuedOut"]>("/certificates")}
          />
        );
      case "timeline":
        return <Timeline events={project.timeline} />;
      default:
        return (
          <Workflow project={project} user={user} committees={committees} />
        );
    }
  }

  const actions: Record<string, React.ReactNode> = {
    documents: project.can_edit && (
      <Action
        label="Upload document"
        variant="primary"
        title="Upload a document"
        description="Same type and title adds a new version. PDF, DOCX or PPTX up to 20 MB."
        path="/documents"
        multipart
        fixed={fixed}
        success="Document uploaded."
        fields={[
          {
            name: "kind",
            label: "Type",
            type: "select",
            options: options([
              "PROPOSAL",
              "PRESENTATION",
              "PROGRESS_REPORT",
              "THESIS",
              "SIMILARITY_REPORT",
              "PAPER",
              "MINUTES",
              "OTHER",
            ]),
          },
          { name: "title", label: "Title" },
          { name: "file", label: "File", type: "file" },
        ]}
      />
    ),
    proposals: project.can_edit && (
      <Action
        label="New revision"
        variant="primary"
        title="Submit a proposal revision"
        description="Earlier revisions are kept."
        path="/proposals"
        fixed={fixed}
        success="Proposal saved."
        fields={[
          { name: "title", label: "Title", defaultValue: project.title },
          { name: "summary", label: "Summary", type: "textarea" },
        ]}
      />
    ),
    presentations: project.can_manage && (
      <Action
        label="Schedule"
        variant="primary"
        title="Schedule a presentation"
        description="Assigning a committee gives its members access to this research."
        path="/presentations"
        fixed={fixed}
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
    ),
    progress: project.can_edit && (
      <Action
        label="Add report"
        variant="primary"
        title="Add a progress report"
        description="Reports are kept as history."
        path="/progress-reports"
        fixed={fixed}
        success="Report added."
        fields={[
          { name: "period", label: "Period" },
          { name: "percent", label: "Percent complete", type: "number" },
          { name: "summary", label: "Summary", type: "textarea" },
          {
            name: "feedback",
            label: "Supervisor feedback",
            type: "textarea",
            optional: true,
          },
        ]}
      />
    ),
    thesis: project.can_edit && (
      <Action
        label="Update thesis"
        variant="primary"
        title="Thesis record"
        description="Only departmental staff can mark a thesis as passed."
        path="/theses"
        method="PUT"
        fixed={fixed}
        success="Thesis saved."
        fields={[
          { name: "title", label: "Title", defaultValue: project.title },
          {
            name: "status",
            label: "Status",
            type: "select",
            options: options([
              "DRAFT",
              "SUBMITTED",
              "UNDER_EXAMINATION",
              "CORRECTIONS",
              "PASSED",
            ]),
          },
          {
            name: "similarity_percent",
            label: "Similarity percent",
            type: "number",
            optional: true,
          },
          {
            name: "defense_on",
            label: "Defense date",
            type: "date",
            optional: true,
          },
        ]}
      />
    ),
    publications: project.can_edit && (
      <Action
        label="Add publication"
        variant="primary"
        title="Add a publication"
        description="The portal records publications; it does not submit them."
        path="/publications"
        fixed={fixed}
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
    ),
    certificates: (issue || project.can_edit) && (
      <Action
        label="Generate document"
        variant="primary"
        title="Generate an application or certificate"
        description="A certificate needs completed, verified research and issuing authority."
        path="/certificates"
        fixed={fixed}
        success="Document generated."
        fields={[
          {
            name: "student_id",
            label: "Student",
            type: "select",
            options: project.students.map((s) => ({
              value: s.id,
              label: `${s.student_no} ${s.name}`,
            })),
          },
          {
            name: "kind",
            label: "Document",
            type: "select",
            options: options([
              ...(issue ? ["COMPLETION_CERTIFICATE"] : []),
              "ENROLLMENT_LETTER",
              "SUPERVISOR_APPLICATION",
              "EXTENSION_APPLICATION",
            ]),
          },
        ]}
      />
    ),
    people: project.can_manage && (
      <Action
        label="Assign supervisor"
        variant="primary"
        title="Assign a supervisor"
        description="A new main supervisor ends the current one; history is kept."
        path={`/projects/${id}/supervisors`}
        success="Supervisor assigned."
        fields={[
          {
            name: "faculty_id",
            label: "Teacher",
            type: "select",
            options: faculty.items.map((f) => ({
              value: f.id,
              label: `${f.name} (${f.department})`,
            })),
          },
          {
            name: "role",
            label: "Role",
            type: "select",
            options: options(["SUPERVISOR", "CO_SUPERVISOR"]),
          },
        ]}
      />
    ),
    workflow: project.can_manage && project.status !== "COMPLETED" && (
      <Action
        label="Change status"
        title="Change project status"
        description="The reason appears in the timeline."
        path={`/projects/${id}/status`}
        success="Status changed."
        fields={[
          {
            name: "status",
            label: "Status",
            type: "select",
            options: options(["ACTIVE", "ON_HOLD", "DISCONTINUED"]),
          },
          { name: "reason", label: "Reason", type: "textarea" },
        ]}
      />
    ),
  };

  return (
    <>
      <PageHeader
        title={project.title}
        description={`${project.code} · ${project.program} · ${project.department}`}
        actions={actions[tab] || null}
      />
      <Card className="mb-4">
        <div className="flex flex-wrap items-center gap-3 text-sm">
          <Status value={project.status} />
          {project.source === "LEGACY" ? (
            <Status value={project.verified ? "LEGACY" : "UNVERIFIED"} />
          ) : null}
          <span>
            Supervisor: <strong>{project.supervisor ?? "No record"}</strong>
          </span>
          <span>
            Students: {project.students.map((s) => s.name).join(", ")}
          </span>
          <span>Started {formatDate(project.started_on)}</span>
          {project.completed_on ? (
            <span>Completed {formatDate(project.completed_on)}</span>
          ) : null}
        </div>
        <p className="mt-2 max-w-3xl text-sm text-muted">{project.abstract}</p>
      </Card>
      <Tabs base={`/projects/${id}`} active={tab} tabs={TABS} />
      <Card>{await content()}</Card>
    </>
  );
}
