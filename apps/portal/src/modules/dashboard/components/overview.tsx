import type { S } from "@/lib/api";
import { ProjectLink } from "@/modules/shared";
import type { User } from "@repo/types";
import { BarList } from "@repo/ui/bar-list";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import { StatCard } from "@repo/ui/stat-card";
import { EmptyState } from "@repo/ui/states";
import { formatDateTime, humanize } from "@repo/utils";

export function Overview({ user, data }: { user: User; data: S["Dashboard"] }) {
  return (
    <>
      <PageHeader
        title={`Welcome, ${user.name}`}
        description="Figures include only the research you are allowed to see."
      />
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Research projects" value={data.projects_total} />
        <StatCard label="Active research" value={data.by_status.ACTIVE ?? 0} />
        <StatCard label="Students" value={data.students_total} />
        <StatCard
          label="Published papers"
          value={data.publications_published}
        />
      </div>
      <div className="mt-4 grid gap-4 xl:grid-cols-2">
        <Card title="Waiting for a decision">
          {data.pending.length === 0 ? (
            <EmptyState title="Nothing is waiting" />
          ) : (
            <ul className="divide-y divide-border/20">
              {data.pending.map((item) => (
                <li
                  key={`${item.project_id}-${item.stage_name}`}
                  className="flex justify-between gap-3 py-2 text-sm"
                >
                  <ProjectLink id={item.project_id} code={item.project_code} />
                  <span>{item.stage_name}</span>
                </li>
              ))}
            </ul>
          )}
        </Card>
        <Card title="Upcoming presentations">
          {data.upcoming.length === 0 ? (
            <EmptyState title="Nothing is scheduled" />
          ) : (
            <ul className="divide-y divide-border/20">
              {data.upcoming.map((item) => (
                <li
                  key={`${item.project_id}-${item.scheduled_at}`}
                  className="flex flex-wrap justify-between gap-2 py-2 text-sm"
                >
                  <ProjectLink id={item.project_id} code={item.project_code} />
                  <span>{humanize(item.kind)}</span>
                  <span className="text-muted">
                    {formatDateTime(item.scheduled_at)} · {item.venue}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </Card>
        <Card title="Research by status">
          <BarList
            data={Object.entries(data.by_status).map(([key, value]) => [
              humanize(key),
              value,
            ])}
          />
        </Card>
        <Card title="Research by starting year">
          <BarList data={Object.entries(data.by_year)} />
        </Card>
      </div>
      <Card title="Recent activity" className="mt-4">
        {data.activity.length === 0 ? (
          <EmptyState title="No activity yet" />
        ) : (
          <ol className="divide-y divide-border/20">
            {data.activity.map((item, index) => (
              <li key={index} className="flex flex-wrap gap-x-3 py-2 text-sm">
                <span className="w-44 text-muted">
                  {formatDateTime(item.occurred_at)}
                </span>
                <ProjectLink id={item.project_id} code={item.project_code} />
                <span className="min-w-0 flex-1">{item.message}</span>
                <span className="text-muted">{item.actor_name}</span>
              </li>
            ))}
          </ol>
        )}
      </Card>
    </>
  );
}
