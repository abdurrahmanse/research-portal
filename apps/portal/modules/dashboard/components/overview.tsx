import type { S } from "@/lib/api";
import type { User } from "@repo/types";
import { BarList } from "@repo/ui/bar-list";
import { Card } from "@repo/ui/card";
import { PageHeader } from "@repo/ui/page-header";
import { humanize } from "@repo/utils";
import { ActivityFeed } from "./activity-feed";
import { PendingList } from "./pending-list";
import { StatGrid } from "./stat-grid";
import { UpcomingList } from "./upcoming-list";

export function Overview({ user, data }: { user: User; data: S["Dashboard"] }) {
  return (
    <>
      <PageHeader
        title={`Welcome, ${user.name}`}
        description="Figures include only the research you are allowed to see."
      />
      <StatGrid data={data} />
      <div className="mt-4 grid gap-4 xl:grid-cols-2">
        <PendingList items={data.pending} />
        <UpcomingList items={data.upcoming} />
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
      <ActivityFeed items={data.activity} />
    </>
  );
}
