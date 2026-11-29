import { SearchForm } from "@repo/web-kit/search-form";

/** The search page's own box. */
export function SearchBox({
  q,
  placeholder,
}: {
  q?: string;
  placeholder: string;
}) {
  return (
    <SearchForm action="/search" className="mb-3 flex-wrap">
      <input
        name="q"
        aria-label={placeholder}
        defaultValue={q}
        placeholder={placeholder}
        className="min-h-11 min-w-0 flex-1 rounded-xl border border-border bg-surface px-3 text-sm sm:max-w-sm"
      />
      <button className="min-h-11 rounded-xl bg-primary px-4 text-sm font-semibold text-white">
        Search
      </button>
    </SearchForm>
  );
}
