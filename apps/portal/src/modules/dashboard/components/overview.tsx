import type { User } from "@repo/types";
import { EmptyState } from "@repo/ui/states";

export function Overview({ user }: { user: User }) {
  return (
    <div className="grid gap-4">
      <section className="rounded-2xl bg-surface p-6 shadow-sm">
        <h1 className="text-2xl font-semibold">Welcome, {user.name}</h1>
        <p className="mt-1 text-muted">{user.email}</p>
      </section>
      <section className="rounded-2xl bg-surface p-6 shadow-sm">
        <h2 className="mb-3 text-lg font-semibold">Pending tasks</h2>
        <EmptyState title="Nothing to do yet">
          Tasks appear here as research modules are released.
        </EmptyState>
      </section>
    </div>
  );
}
