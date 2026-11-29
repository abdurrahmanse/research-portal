import { load, type S, type SearchParams } from "@/lib/api";
import { Filter, ProjectLink } from "@/modules/shared";
import { Card } from "@repo/ui/card";
import { DataTable } from "@repo/ui/data-display";
import { PageHeader } from "@repo/ui/page-header";
import { Status } from "@repo/ui/status";
import type { Metadata } from "next";
import Link from "next/link";
import { redirect } from "next/navigation";

export const metadata: Metadata = { title: "Search" };

export default async function SearchPage({
  searchParams,
}: {
  searchParams: SearchParams;
}) {
  const q = ((await searchParams).q ?? "").trim();
  const results =
    q.length >= 2 ? await load<S["Results"]>("/search", { q }) : null;
  // An exact student ID opens the profile directly.
  const exact = results?.students.find(
    (s) => s.student_no.toLowerCase() === q.toLowerCase(),
  );
  if (exact) redirect(`/students/${exact.student_id}`);
  return (
    <>
      <PageHeader
        title="Search"
        description="Results include only what you are allowed to see."
      />
      <Filter q={q} placeholder="Student ID, name, title or code" />
      {results ? (
        <div className="grid gap-4">
          <Card title="Students">
            <DataTable
              empty="No students match"
              rows={results.students}
              rowKey={(s) => `${s.student_id}-${s.student_no}`}
              columns={[
                {
                  header: "Student ID",
                  cell: (s) => (
                    <span className="font-mono">{s.student_no}</span>
                  ),
                },
                {
                  header: "Name",
                  cell: (s) => (
                    <Link
                      className="text-primary underline"
                      href={`/students/${s.student_id}`}
                    >
                      {s.name}
                    </Link>
                  ),
                },
              ]}
            />
          </Card>
          <Card title="Research">
            <DataTable
              empty="No research matches"
              rows={results.projects}
              rowKey={(p) => p.id}
              columns={[
                {
                  header: "Research",
                  cell: (p) => (
                    <ProjectLink id={p.id} code={p.code} title={p.title} />
                  ),
                },
                { header: "Status", cell: (p) => <Status value={p.status} /> },
              ]}
            />
          </Card>
        </div>
      ) : (
        <p className="text-sm text-muted">Enter at least two characters.</p>
      )}
    </>
  );
}
