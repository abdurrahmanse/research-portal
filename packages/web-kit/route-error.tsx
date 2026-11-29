"use client";

import { ErrorState } from "@repo/ui/states";

export function RouteError({ reset }: { reset: () => void }) {
  return (
    <main className="p-6">
      <ErrorState message="This page could not be loaded." onRetry={reset} />
    </main>
  );
}
