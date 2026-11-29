import { cn } from "@repo/utils";
import Link from "next/link";

export function ProjectLink({
  id,
  code,
  title,
}: {
  id: string;
  code: string;
  title?: string;
}) {
  return (
    <Link
      href={`/projects/${id}`}
      className="font-semibold text-primary underline"
    >
      {code}
      {title ? (
        <span className="block font-normal text-foreground">{title}</span>
      ) : null}
    </Link>
  );
}

export function Tabs({
  base,
  active,
  tabs,
}: {
  base: string;
  active: string;
  tabs: [string, string][];
}) {
  return (
    <nav aria-label="Sections" className="mb-4 flex flex-wrap gap-1">
      {tabs.map(([key, label]) => (
        <Link
          key={key}
          href={`${base}?tab=${key}`}
          aria-current={key === active ? "page" : undefined}
          className={cn(
            "rounded-lg border border-border/40 bg-surface px-3 py-2 text-sm font-medium",
            key === active && "border-primary bg-primary text-white",
          )}
        >
          {label}
        </Link>
      ))}
    </nav>
  );
}

/** "Next page" for a cursor-paginated list, keeping the current filters. */
export function Pager({
  path,
  params,
  next,
}: {
  path: string;
  params: Record<string, string | undefined>;
  next?: string | null;
}) {
  if (!next && !params.cursor) return null;
  const link = (cursor?: string) => {
    const query = new URLSearchParams();
    for (const [key, value] of Object.entries({ ...params, cursor })) {
      if (value) query.set(key, value);
    }
    return `${path}?${query}`;
  };
  return (
    <div className="mt-3 flex gap-3 text-sm">
      {params.cursor ? (
        <Link href={link(undefined)} className="text-primary underline">
          First page
        </Link>
      ) : null}
      {next ? (
        <Link href={link(next)} className="text-primary underline">
          Next page
        </Link>
      ) : null}
    </div>
  );
}

export function Filter({
  q,
  placeholder,
  select,
}: {
  q?: string;
  placeholder: string;
  select?: { name: string; label: string; value?: string; options: string[] };
}) {
  return (
    <form className="mb-3 flex flex-wrap gap-2">
      <label className="sr-only" htmlFor="filter-q">
        {placeholder}
      </label>
      <input
        id="filter-q"
        name="q"
        defaultValue={q}
        placeholder={placeholder}
        className="min-h-11 min-w-0 flex-1 rounded-xl border border-border bg-surface px-3 text-sm sm:max-w-sm"
      />
      {select ? (
        <select
          name={select.name}
          aria-label={select.label}
          defaultValue={select.value ?? ""}
          className="min-h-11 rounded-xl border border-border bg-surface px-3 text-sm"
        >
          <option value="">{select.label}: all</option>
          {select.options.map((option) => (
            <option key={option} value={option}>
              {option.replaceAll("_", " ").toLowerCase()}
            </option>
          ))}
        </select>
      ) : null}
      <button className="min-h-11 rounded-xl bg-primary px-4 text-sm font-semibold text-white">
        Search
      </button>
    </form>
  );
}
