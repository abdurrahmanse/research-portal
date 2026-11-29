import type { S } from "@/lib/api";

export interface Filters {
  text: string;
  kind: string;
  department: string;
}

export const NO_FILTERS: Filters = { text: "", kind: "", department: "" };

export function matches(committee: S["CommitteeOut"], filters: Filters) {
  const haystack = [committee.name, ...committee.members.map((m) => m.name)]
    .join(" ")
    .toLowerCase();
  return (
    haystack.includes(filters.text.toLowerCase()) &&
    (!filters.kind || committee.kind === filters.kind) &&
    (!filters.department ||
      (committee.department ?? "University") === filters.department)
  );
}

const control =
  "min-h-10 rounded-xl border border-border bg-surface px-3 text-sm";

export function CommitteeFilters({
  committees,
  value,
  onChange,
  shown,
}: {
  committees: S["CommitteeOut"][];
  value: Filters;
  onChange: (filters: Filters) => void;
  shown: number;
}) {
  const distinct = (values: string[]) => [...new Set(values)].sort();
  const select = (
    key: "kind" | "department",
    label: string,
    values: string[],
  ) => (
    <select
      aria-label={`Filter by ${label}`}
      value={value[key]}
      onChange={(e) => onChange({ ...value, [key]: e.target.value })}
      className={control}
    >
      <option value="">{label}: all</option>
      {values.map((item) => (
        <option key={item}>{item}</option>
      ))}
    </select>
  );
  return (
    <div className="mb-3 flex flex-wrap items-center gap-2">
      <input
        type="search"
        aria-label="Search committees or members"
        placeholder="Search committee or member"
        value={value.text}
        onChange={(e) => onChange({ ...value, text: e.target.value })}
        className={`${control} min-w-0 flex-1 sm:max-w-xs`}
      />
      {select("kind", "Type", distinct(committees.map((c) => c.kind)))}
      {select(
        "department",
        "Department",
        distinct(committees.map((c) => c.department ?? "University")),
      )}
      <p role="status" className="ml-auto text-sm text-muted">
        {shown} of {committees.length}
      </p>
    </div>
  );
}
