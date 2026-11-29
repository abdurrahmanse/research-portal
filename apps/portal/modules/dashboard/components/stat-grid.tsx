import type { S } from "@/lib/api";
import { StatCard } from "@repo/ui/stat-card";

export function StatGrid({ data }: { data: S["Dashboard"] }) {
  return (
    <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
      <StatCard label="Research projects" value={data.projects_total} />
      <StatCard label="Active research" value={data.by_status.ACTIVE ?? 0} />
      <StatCard label="Students" value={data.students_total} />
      <StatCard label="Published papers" value={data.publications_published} />
    </div>
  );
}
