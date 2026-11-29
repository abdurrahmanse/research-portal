import type { S } from "@/lib/api";
import { ProjectLink } from "@/modules/shared";
import { DataTable } from "@repo/ui/data-display";
import { Status } from "@repo/ui/status";
import { humanize } from "@repo/utils";
import Link from "next/link";

export function ProjectList({ rows }: { rows: S["ProjectRow"][] }) {
  return (
    <DataTable
      empty="No research projects found"
      rows={rows}
      rowKey={(p) => p.id}
      columns={[
        {
          header: "Research",
          cell: (p) => <ProjectLink id={p.id} code={p.code} title={p.title} />,
        },
        {
          header: "Students",
          cell: (p) =>
            p.students.map((s) => (
              <Link
                key={s.id}
                href={`/students/${s.id}`}
                className="block text-primary underline"
              >
                {s.name}{" "}
                <span className="font-mono text-xs">{s.student_no}</span>
              </Link>
            )),
        },
        { header: "Supervisor", cell: (p) => p.supervisor ?? "No record" },
        {
          header: "Program",
          cell: (p) => `${p.program} (${humanize(p.level)})`,
        },
        {
          header: "Stage",
          cell: (p) => (
            <>
              {p.current_stage ?? "All stages approved"}
              <span className="block text-xs text-muted">
                {p.stages_approved} of {p.stages_total} approved
              </span>
            </>
          ),
        },
        {
          header: "Status",
          cell: (p) => (
            <div className="grid justify-items-start gap-1">
              <Status value={p.status} />
              {p.source === "LEGACY" ? (
                <Status value={p.verified ? "LEGACY" : "UNVERIFIED"} />
              ) : null}
            </div>
          ),
        },
      ]}
    />
  );
}
