"use client";

import type { S } from "@/lib/api";
import { ProjectLink, StudentLink } from "@/modules/shared";
import { DataTable } from "@repo/ui/data-table";
import { humanize } from "@repo/utils";
import { ProjectStatus } from "./project-status";

export function ProjectsTable({
  rows,
  plain,
}: {
  rows: S["ProjectRow"][];
  plain?: boolean;
}) {
  return (
    <DataTable
      empty="No research projects found"
      name="research-projects"
      plain={plain}
      rows={rows}
      rowKey={(p) => p.id}
      columns={[
        {
          header: "Research",
          value: (p) => `${p.code} ${p.title}`,
          cell: (p) => <ProjectLink id={p.id} code={p.code} title={p.title} />,
        },
        {
          header: "Students",
          value: (p) =>
            p.students.map((s) => `${s.name} ${s.student_no}`).join(", "),
          cell: (p) =>
            p.students.map((s) => (
              <StudentLink
                key={s.id}
                id={s.id}
                name={s.name}
                number={s.student_no}
              />
            )),
        },
        {
          header: "Supervisor",
          filter: !plain,
          value: (p) => p.supervisor ?? "No record",
          cell: (p) => p.supervisor ?? "No record",
        },
        {
          header: "Program",
          filter: !plain,
          value: (p) => p.program,
          cell: (p) => `${p.program} (${humanize(p.level)})`,
        },
        {
          header: "Department",
          filter: !plain,
          defaultHidden: true,
          value: (p) => p.department,
          cell: (p) => p.department,
        },
        {
          header: "Stage",
          filter: !plain,
          value: (p) => p.current_stage ?? "All approved",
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
          header: "Started",
          defaultHidden: true,
          value: (p) => p.started_on,
          cell: (p) => p.started_on,
        },
        {
          header: "Status",
          filter: !plain,
          value: (p) => humanize(p.status),
          cell: (p) => <ProjectStatus project={p} />,
        },
      ]}
    />
  );
}
