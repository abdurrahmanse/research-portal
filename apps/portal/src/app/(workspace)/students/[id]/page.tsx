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
import { ProjectList, Timeline } from "@/modules/research";
import { Tabs } from "@/modules/shared";
import { Card } from "@repo/ui/card";
import { DataTable } from "@repo/ui/data-display";
import { PageHeader } from "@repo/ui/page-header";
import { Status } from "@repo/ui/status";
import { humanize } from "@repo/utils";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Student profile" };

const TABS: [string, string][] = [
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

export default async function StudentPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: SearchParams;
}) {
  const { id } = await params;
  const tab = (await searchParams).tab ?? "overview";
  const student = await load<S["StudentOut"]>(`/students/${id}`);
  const projects = await load<S["Page_ProjectRow_"]>("/projects", {
    student_id: id,
    limit: 100,
  });
  const records = <T,>(path: string) =>
    load<{ items: T[] }>(path, { student_id: id, limit: 100 });

  async function content() {
    switch (tab) {
      case "timeline": {
        const details = await Promise.all(
          projects.items.map((p) =>
            load<S["ProjectDetail"]>(`/projects/${p.id}`),
          ),
        );
        return details.map((d) => (
          <section key={d.id} className="mb-4">
            <h2 className="mb-2 font-semibold">
              {d.code}: {d.title}
            </h2>
            <Timeline events={d.timeline} />
          </section>
        ));
      }
      case "proposals":
        return (
          <ProposalTable
            rows={(await records<S["ProposalOut"]>("/proposals")).items}
          />
        );
      case "decisions":
        return (
          <DecisionTable
            rows={(await records<S["DecisionOut"]>("/reviews")).items}
          />
        );
      case "presentations":
        return (
          <PresentationTable
            rows={(await records<S["PresentationOut"]>("/presentations")).items}
          />
        );
      case "progress":
        return (
          <ProgressTable
            rows={(await records<S["ReportOut"]>("/progress-reports")).items}
          />
        );
      case "documents":
        return (
          <DocumentTable
            rows={(await records<S["DocumentOut"]>("/documents")).items}
          />
        );
      case "thesis":
        return (
          <ThesisTable
            rows={(await records<S["ThesisOut"]>("/theses")).items}
          />
        );
      case "publications":
        return (
          <PublicationTable
            rows={(await records<S["PublicationOut"]>("/publications")).items}
          />
        );
      case "certificates":
        return (
          <IssuedTable
            rows={(await records<S["IssuedOut"]>("/certificates")).items}
          />
        );
      default: {
        const details = await Promise.all(
          projects.items.map((p) =>
            load<S["ProjectDetail"]>(`/projects/${p.id}`),
          ),
        );
        return (
          <>
            <h2 className="mb-2 font-semibold">Academic record</h2>
            <DataTable
              empty="No enrollment"
              rows={student.enrollments}
              rowKey={(e) => e.id}
              columns={[
                {
                  header: "Student ID",
                  cell: (e) => (
                    <span className="font-mono">{e.student_no}</span>
                  ),
                },
                {
                  header: "Program",
                  cell: (e) => `${e.program} (${humanize(e.level)})`,
                },
                { header: "Session", cell: (e) => e.session },
                { header: "Status", cell: (e) => <Status value={e.status} /> },
              ]}
            />
            <h2 className="mt-5 mb-2 font-semibold">Research projects</h2>
            <ProjectList rows={projects.items} />
            <h2 className="mt-5 mb-2 font-semibold">Supervision history</h2>
            <DataTable
              empty="No supervision on record"
              rows={details.flatMap((d) =>
                d.supervision.map((s) => ({ ...s, code: d.code })),
              )}
              rowKey={(s) =>
                `${s.code}-${s.faculty_id}-${s.role}-${s.started_on}`
              }
              columns={[
                { header: "Research", cell: (s) => s.code },
                { header: "Teacher", cell: (s) => s.name },
                { header: "Role", cell: (s) => humanize(s.role) },
                {
                  header: "Period",
                  cell: (s) => `${s.started_on} to ${s.ended_on ?? "present"}`,
                },
              ]}
            />
          </>
        );
      }
    }
  }

  return (
    <>
      <PageHeader
        title={student.name}
        description={`${student.enrollments.map((e) => e.student_no).join(", ")}${student.email ? ` · ${student.email}` : ""}`}
      />
      <Tabs base={`/students/${id}`} active={tab} tabs={TABS} />
      <Card>
        {projects.items.length === 0 && tab !== "overview" ? (
          <p className="text-sm text-muted">
            No research you can see is linked to this student.
          </p>
        ) : (
          await content()
        )}
      </Card>
    </>
  );
}
