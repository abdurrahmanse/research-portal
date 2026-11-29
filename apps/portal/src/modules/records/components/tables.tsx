import type { S } from "@/lib/api";
import { Action, ProjectLink } from "@/modules/shared";
import { DataTable, type Column } from "@repo/ui/data-display";
import { Status } from "@repo/ui/status";
import { formatDate, formatDateTime, humanize } from "@repo/utils";

interface ProjectRecord {
  id: string;
  project_id: string;
  project_code: string;
  project_title: string;
}

/** The project column is omitted on a single project's own page. */
function table<T extends ProjectRecord>(empty: string, columns: Column<T>[]) {
  return function RecordTable({
    rows,
    showProject = true,
  }: {
    rows: T[];
    showProject?: boolean;
  }) {
    const project: Column<T> = {
      header: "Research",
      cell: (r) => (
        <ProjectLink
          id={r.project_id}
          code={r.project_code}
          title={r.project_title}
        />
      ),
    };
    return (
      <DataTable
        empty={empty}
        rows={rows}
        rowKey={(r) => r.id}
        columns={showProject ? [project, ...columns] : columns}
      />
    );
  };
}

const date = (value: string | null | undefined) =>
  value ? formatDate(value) : "No record";

export const ProposalTable = table<S["ProposalOut"]>("No proposals yet", [
  { header: "Revision", cell: (r) => r.revision },
  {
    header: "Summary",
    cell: (r) => <span className="line-clamp-3 max-w-md">{r.summary}</span>,
  },
  { header: "Submitted", cell: (r) => date(r.submitted_on) },
  { header: "Status", cell: (r) => <Status value={r.status} /> },
]);

export const DecisionTable = table<S["DecisionOut"]>("No decisions recorded", [
  {
    header: "Stage",
    cell: (r) => (
      <>
        <span className="font-semibold">{r.stage_name}</span>
        <span className="block text-xs text-muted">Attempt {r.attempt}</span>
      </>
    ),
  },
  { header: "Outcome", cell: (r) => <Status value={r.outcome} /> },
  {
    header: "Decided by",
    cell: (r) => (
      <>
        {r.decided_by}
        <span className="block text-xs text-muted">
          {r.resolution_no ?? "No resolution number"} · entered by{" "}
          {r.recorded_by}
        </span>
        {r.roster.length ? (
          <details className="text-xs">
            <summary className="cursor-pointer text-primary">
              Members at the time
            </summary>
            {r.roster.map((m) => (
              <span key={m.name} className="block">
                {m.name} ({humanize(m.role)})
              </span>
            ))}
          </details>
        ) : null}
      </>
    ),
  },
  {
    header: "Comment",
    cell: (r) => <span className="block max-w-xs">{r.comment}</span>,
  },
  { header: "Date", cell: (r) => date(r.decided_on) },
]);

export function PresentationTable({
  rows,
  showProject = true,
  canRecord = false,
}: {
  rows: S["PresentationOut"][];
  showProject?: boolean;
  canRecord?: boolean;
}) {
  const Table = table<S["PresentationOut"]>("No presentations", [
    { header: "Type", cell: (r) => humanize(r.kind) },
    { header: "When", cell: (r) => formatDateTime(r.scheduled_at) },
    { header: "Where", cell: (r) => r.venue },
    { header: "Committee", cell: (r) => r.committee ?? "None" },
    { header: "Remarks", cell: (r) => r.remarks || "—" },
    {
      header: "Status",
      cell: (r) => (
        <div className="grid justify-items-start gap-2">
          <Status value={r.status} />
          {canRecord && r.status === "SCHEDULED" ? (
            <Action
              label="Record result"
              title="Record the result"
              description="Close this presentation."
              path={`/presentations/${r.id}/result`}
              success="Result recorded."
              fields={[
                {
                  name: "status",
                  label: "Result",
                  type: "select",
                  options: [
                    { value: "COMPLETED", label: "Completed" },
                    { value: "CANCELLED", label: "Cancelled" },
                  ],
                },
                { name: "remarks", label: "Remarks", type: "textarea" },
              ]}
            />
          ) : null}
        </div>
      ),
    },
  ]);
  return <Table rows={rows} showProject={showProject} />;
}

export const ProgressTable = table<S["ReportOut"]>("No progress reports", [
  { header: "Period", cell: (r) => r.period },
  {
    header: "Progress",
    cell: (r) => (
      <>
        <progress
          value={r.percent}
          max={100}
          className="w-24"
          aria-label={`${r.percent}% complete`}
        />
        <span className="block text-xs">{r.percent}%</span>
      </>
    ),
  },
  {
    header: "Summary",
    cell: (r) => <span className="block max-w-sm">{r.summary}</span>,
  },
  { header: "Supervisor feedback", cell: (r) => r.feedback || "—" },
  { header: "Submitted", cell: (r) => date(r.submitted_on) },
]);

export const ThesisTable = table<S["ThesisOut"]>("No thesis record", [
  { header: "Thesis", cell: (r) => r.title },
  { header: "Status", cell: (r) => <Status value={r.status} /> },
  {
    header: "Similarity",
    cell: (r) =>
      r.similarity_percent === null ? "No record" : `${r.similarity_percent}%`,
  },
  { header: "Submitted", cell: (r) => date(r.submitted_on) },
  { header: "Completed", cell: (r) => date(r.completed_on) },
]);

export const PublicationTable = table<S["PublicationOut"]>("No publications", [
  {
    header: "Publication",
    cell: (r) => (
      <>
        <span className="font-semibold">{r.title}</span>
        <span className="block text-xs text-muted">{r.authors}</span>
      </>
    ),
  },
  { header: "Venue", cell: (r) => `${r.venue} (${humanize(r.venue_type)})` },
  { header: "DOI", cell: (r) => r.doi ?? "—" },
  {
    header: "Published",
    cell: (r) => (r.published_on ? formatDate(r.published_on) : "—"),
  },
  { header: "Status", cell: (r) => <Status value={r.status} /> },
]);

const KB = 1024;

export const DocumentTable = table<S["DocumentOut"]>("No documents uploaded", [
  {
    header: "Document",
    cell: (r) => (
      <>
        <span className="font-semibold">{r.title}</span>
        <span className="block text-xs text-muted">{humanize(r.kind)}</span>
      </>
    ),
  },
  {
    header: "Versions",
    cell: (r) => (
      <ul>
        {r.versions.map((v) => (
          <li key={v.id}>
            <a
              className="text-primary underline"
              href={`/api/v1/documents/versions/${v.id}/file`}
            >
              Version {v.version_no}
            </a>{" "}
            <span className="text-xs text-muted">
              {Math.ceil(v.size_bytes / KB)} KB · {v.uploaded_by} ·{" "}
              {formatDate(v.created_at)}
            </span>
          </li>
        ))}
      </ul>
    ),
  },
]);

export function IssuedTable({
  rows,
  showProject = true,
  canRevoke = false,
}: {
  rows: S["IssuedOut"][];
  showProject?: boolean;
  canRevoke?: boolean;
}) {
  const Table = table<S["IssuedOut"]>("Nothing has been issued", [
    {
      header: "Document",
      cell: (r) => (
        <>
          <span className="font-semibold">{humanize(r.kind)}</span>
          <span className="block font-mono text-xs">{r.serial_no}</span>
        </>
      ),
    },
    { header: "Student", cell: (r) => r.student_name },
    {
      header: "Issued",
      cell: (r) => `${formatDate(r.issued_on)} by ${r.issued_by}`,
    },
    { header: "Status", cell: (r) => <Status value={r.status} /> },
    {
      header: "Actions",
      cell: (r) => (
        <div className="grid justify-items-start gap-1.5">
          <a
            className="text-primary underline"
            href={`/api/v1/certificates/${r.id}/pdf`}
          >
            Download PDF
          </a>
          <a
            className="text-primary underline"
            href={`/verify/${r.verify_code}`}
          >
            Verification page
          </a>
          {canRevoke && r.status === "ISSUED" ? (
            <Action
              label="Revoke"
              variant="danger"
              title="Revoke this document"
              description="It stays on record and verification will show it as not valid."
              path={`/certificates/${r.id}/revocation`}
              success="Revoked."
              fields={[{ name: "reason", label: "Reason", type: "textarea" }]}
            />
          ) : null}
        </div>
      ),
    },
  ]);
  return <Table rows={rows} showProject={showProject} />;
}
