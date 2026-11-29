"use client";

import { ErrorState } from "@repo/ui/states";

export default function ErrorBoundary({ reset }: { reset: () => void }) {
  return (
    <main className="p-6">
      <ErrorState message="This page could not be loaded." onRetry={reset} />
    </main>
  );
}
