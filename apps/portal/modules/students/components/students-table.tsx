"use client";

import type { S } from "@/lib/api";
import { StudentLink } from "@/modules/shared";
import { DataTable } from "@repo/ui/data-table";
import { Status } from "@repo/ui/status";
import { humanize } from "@repo/utils";

type Student = S["StudentOut"];

// A filter works on one value, so the latest enrollment represents the student.
const latest = (student: Student) => student.enrollments.at(-1);

export function StudentsTable({ rows }: { rows: Student[] }) {
  return (
    <DataTable
      empty="No students found"
      name="students"
      rows={rows}
      rowKey={(s) => s.id}
      columns={[
        {
          header: "Student ID",
          value: (s) => s.enrollments.map((e) => e.student_no).join(" "),
          cell: (s) => (
            <span className="font-mono">
              {s.enrollments.map((e) => e.student_no).join(", ")}
            </span>
          ),
        },
        {
          header: "Name",
          value: (s) => s.name,
          cell: (s) => <StudentLink id={s.id} name={s.name} />,
        },
        {
          header: "Program",
          filter: true,
          value: (s) => latest(s)?.program,
          cell: (s) => s.enrollments.map((e) => e.program).join(", "),
        },
        {
          header: "Level",
          filter: true,
          value: (s) => humanize(latest(s)?.level ?? ""),
          cell: (s) => humanize(latest(s)?.level ?? ""),
        },
        {
          header: "Session",
          filter: true,
          value: (s) => latest(s)?.session,
          cell: (s) => s.enrollments.map((e) => e.session).join(", "),
        },
        {
          header: "Status",
          filter: true,
          value: (s) => humanize(latest(s)?.status ?? ""),
          cell: (s) =>
            s.enrollments.map((e) => <Status key={e.id} value={e.status} />),
        },
        {
          header: "Email",
          defaultHidden: true,
          value: (s) => s.email,
          cell: (s) => s.email ?? "—",
        },
      ]}
    />
  );
}
