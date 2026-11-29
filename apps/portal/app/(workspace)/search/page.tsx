import { load, type S, type SearchParams } from "@/lib/api";
import { ProjectResults, StudentResults } from "@/modules/search";
import { SearchBox } from "@/modules/shared";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import type { Metadata } from "next";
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
      <SearchBox q={q} placeholder="Student ID, name, title or code" />
      {results ? (
        <div className="grid gap-4">
          <Card title="Students">
            <StudentResults rows={results.students} />
          </Card>
          <Card title="Research">
            <ProjectResults rows={results.projects} />
          </Card>
        </div>
      ) : (
        <p className="text-sm text-muted">Enter at least two characters.</p>
      )}
    </>
  );
}
