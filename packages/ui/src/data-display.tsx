import { cn } from "@repo/utils";
import type { ReactNode } from "react";
import { EmptyState } from "./states";

export function PageHeader({
  title,
  description,
  actions,
}: {
  title: string;
  description?: ReactNode;
  actions?: ReactNode;
}) {
  return (
    <div className="mb-4 flex flex-wrap items-start justify-between gap-3">
      <div className="min-w-0">
        <h1 className="text-2xl font-semibold">{title}</h1>
        {description ? (
          <p className="mt-1 text-sm text-muted">{description}</p>
        ) : null}
      </div>
      {actions ? <div className="flex flex-wrap gap-2">{actions}</div> : null}
    </div>
  );
}

export function Card({
  title,
  children,
  className,
}: {
  title?: string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section
      className={cn(
        "min-w-0 rounded-2xl bg-surface p-4 shadow-sm sm:p-5",
        className,
      )}
    >
      {title ? <h2 className="mb-3 text-lg font-semibold">{title}</h2> : null}
      {children}
    </section>
  );
}

export function StatCard({
  label,
  value,
  hint,
}: {
  label: string;
  value: ReactNode;
  hint?: string;
}) {
  return (
    <div className="rounded-2xl border-l-4 border-progress bg-surface p-4 shadow-sm">
      <p className="text-sm text-muted">{label}</p>
      <p className="mt-1 text-3xl font-bold text-navigation">{value}</p>
      {hint ? <p className="text-xs text-muted">{hint}</p> : null}
    </div>
  );
}

/** Labelled horizontal bars. The number is always written out. */
export function BarList({ data }: { data: [string, number][] }) {
  const max = Math.max(1, ...data.map(([, value]) => value));
  return (
    <ul className="grid gap-2">
      {data.map(([label, value]) => (
        <li
          key={label}
          className="grid grid-cols-[8rem_1fr_2.5rem] items-center gap-2 text-sm"
        >
          <span className="truncate">{label}</span>
          <span aria-hidden className="h-3 rounded-full bg-background">
            <span
              className="block h-3 rounded-full bg-progress"
              style={{ width: `${(value / max) * 100}%` }}
            />
          </span>
          <span className="text-right font-semibold">{value}</span>
        </li>
      ))}
    </ul>
  );
}

export interface Column<T> {
  header: string;
  cell: (row: T) => ReactNode;
}

export function DataTable<T>({
  columns,
  rows,
  rowKey,
  empty,
}: {
  columns: Column<T>[];
  rows: T[];
  rowKey: (row: T) => string;
  empty: string;
}) {
  if (rows.length === 0) return <EmptyState title={empty} />;
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[36rem] text-left text-sm">
        <thead>
          <tr className="border-b border-border/50 text-muted">
            {columns.map((column) => (
              <th
                key={column.header}
                scope="col"
                className="px-2 py-2 font-semibold"
              >
                {column.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr
              key={rowKey(row)}
              className="border-b border-border/20 align-top"
            >
              {columns.map((column) => (
                <td key={column.header} className="px-2 py-2.5">
                  {column.cell(row)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
