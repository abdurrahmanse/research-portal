"use client";

import { DataTable, type Column } from "@repo/ui/data-table";
import { ProjectLink } from "./project-link";

export interface ProjectRecord {
  id: string;
  project_id: string;
  project_code: string;
  project_title: string;
}

export interface RecordTableProps<T> {
  rows: T[];
  /** False on a single project's own page, where the column would repeat. */
  showProject?: boolean;
}

/** A table of anything that belongs to a research project. */
export function RecordTable<T extends ProjectRecord>({
  rows,
  columns,
  showProject = true,
  empty,
  name,
}: RecordTableProps<T> & {
  columns: Column<T>[];
  empty: string;
  name: string;
}) {
  const project: Column<T> = {
    header: "Research",
    value: (r) => `${r.project_code} ${r.project_title}`,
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
      name={name}
      rows={rows}
      rowKey={(r) => r.id}
      columns={showProject ? [project, ...columns] : columns}
    />
  );
}
