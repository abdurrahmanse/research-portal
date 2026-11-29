"use client";

import type { S } from "@/lib/api";
import { EmptyState } from "@repo/ui/states";
import { useState } from "react";
import { CommitteeCard } from "./committee-card";
import { CommitteeFilters, matches, NO_FILTERS } from "./committee-filters";

export function CommitteeDirectory({
  committees,
  canManage,
}: {
  committees: S["CommitteeOut"][];
  canManage: boolean;
}) {
  const [filters, setFilters] = useState(NO_FILTERS);
  const shown = committees.filter((committee) => matches(committee, filters));
  return (
    <>
      <CommitteeFilters
        committees={committees}
        value={filters}
        onChange={setFilters}
        shown={shown.length}
      />
      {shown.length === 0 ? (
        <EmptyState title="No committee matches these filters" />
      ) : null}
      <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
        {shown.map((committee) => (
          <CommitteeCard
            key={committee.id}
            committee={committee}
            canManage={canManage}
          />
        ))}
      </div>
    </>
  );
}
