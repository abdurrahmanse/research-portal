import type { Column } from "@tanstack/react-table";

export function FacetFilter<T>({ column }: { column: Column<T> }) {
  const options = [...column.getFacetedUniqueValues()]
    .filter(([value]) => value !== "")
    .sort(([a], [b]) => String(a).localeCompare(String(b)));
  const label = column.id;

  return (
    <select
      aria-label={`Filter by ${label}`}
      value={(column.getFilterValue() as string | undefined) ?? ""}
      onChange={(event) =>
        column.setFilterValue(event.target.value || undefined)
      }
      className="min-h-10 max-w-56 rounded-xl border border-border bg-surface px-3 text-sm"
    >
      <option value="">{label}: all</option>
      {options.map(([value, count]) => (
        <option key={String(value)} value={String(value)}>
          {String(value)} ({count})
        </option>
      ))}
    </select>
  );
}
