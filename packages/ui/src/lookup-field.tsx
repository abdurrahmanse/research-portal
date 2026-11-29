"use client";

// Chooses people by searching, so no list is silently cut off at one page.
import { useCallback, useEffect, useRef, useState } from "react";

export interface Option {
  value: string;
  label: string;
}

export type LookupKind = "students" | "faculty";

interface Person {
  id: string;
  name: string;
  department?: string;
  enrollments?: {
    id: string;
    student_no: string;
    program: string;
    program_id: string;
    status: string;
  }[];
}

const PAGE = 20;

function toOptions(
  kind: LookupKind,
  items: Person[],
  programId: string,
): Option[] {
  if (kind === "faculty") {
    return items.map((p) => ({
      value: p.id,
      label: `${p.name} (${p.department})`,
    }));
  }
  // Research links enrollments, limited to the chosen program.
  return items.flatMap((p) =>
    (p.enrollments ?? [])
      .filter(
        (e) =>
          e.status === "ENROLLED" && (!programId || e.program_id === programId),
      )
      .map((e) => ({
        value: e.id,
        label: `${e.student_no} ${p.name} (${e.program})`,
      })),
  );
}

export function LookupField({
  name,
  label,
  kind,
  multiple = false,
  hint,
}: {
  name: string;
  label: string;
  kind: LookupKind;
  multiple?: boolean;
  hint?: string;
}) {
  const root = useRef<HTMLFieldSetElement>(null);
  const [term, setTerm] = useState("");
  const [programId, setProgramId] = useState("");
  const [results, setResults] = useState<Option[]>([]);
  const [selected, setSelected] = useState<Option[]>([]);
  const [more, setMore] = useState(false);
  const [failed, setFailed] = useState(false);

  // Follow the form's program choice, when it has one.
  useEffect(() => {
    const form = root.current?.closest("form");
    if (!form || kind !== "students") return;
    const read = () => {
      const control = form.elements.namedItem("program_id");
      const value = control instanceof HTMLSelectElement ? control.value : "";
      setProgramId((current) => {
        if (current !== value) setSelected([]);
        return value;
      });
    };
    form.addEventListener("change", read);
    return () => form.removeEventListener("change", read);
  }, [kind]);

  const search = useCallback(
    async (signal: AbortSignal) => {
      const query = new URLSearchParams({ limit: String(PAGE) });
      if (term.trim()) query.set("q", term.trim());
      if (programId) query.set("program_id", programId);
      try {
        const response = await fetch(`/api/v1/${kind}?${query}`, { signal });
        if (!response.ok) throw new Error(String(response.status));
        const page = (await response.json()) as {
          items: Person[];
          next_cursor: string | null;
        };
        setResults(toOptions(kind, page.items, programId));
        setMore(Boolean(page.next_cursor));
        setFailed(false);
      } catch {
        if (!signal.aborted) setFailed(true);
      }
    },
    [kind, term, programId],
  );

  useEffect(() => {
    const controller = new AbortController();
    const timer = setTimeout(() => void search(controller.signal), 250);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [search]);

  const isSelected = (option: Option) =>
    selected.some((s) => s.value === option.value);
  const toggle = (option: Option) =>
    setSelected((current) => {
      if (!multiple) return [option];
      return current.some((s) => s.value === option.value)
        ? current.filter((s) => s.value !== option.value)
        : [...current, option];
    });
  // Chosen entries stay listed, and so stay in the form, while searching.
  const shown = [...selected, ...results.filter((r) => !isSelected(r))];

  return (
    <fieldset
      ref={root}
      className="grid gap-2 rounded-xl border border-border p-3"
    >
      <legend className="text-sm font-medium">{label}</legend>
      <input
        type="search"
        aria-label={`Search ${label}`}
        placeholder={
          kind === "students" ? "Student ID or name" : "Name or email"
        }
        value={term}
        onChange={(event) => setTerm(event.target.value)}
        onKeyDown={(event) => event.key === "Enter" && event.preventDefault()}
        className="min-h-10 rounded-lg border border-border bg-surface px-3 text-sm"
      />
      <div className="grid max-h-44 gap-1 overflow-y-auto">
        {shown.map((option) => (
          <label key={option.value} className="flex items-center gap-2 text-sm">
            <input
              type={multiple ? "checkbox" : "radio"}
              name={name}
              value={option.value}
              checked={isSelected(option)}
              onChange={() => toggle(option)}
            />
            {option.label}
          </label>
        ))}
        {shown.length === 0 ? (
          <p className="text-sm text-muted">No matches.</p>
        ) : null}
      </div>
      {failed ? (
        <p role="alert" className="text-xs text-danger">
          The search failed.
        </p>
      ) : null}
      {more ? (
        <p className="text-xs text-muted">
          More results exist. Type to narrow the search.
        </p>
      ) : null}
      {hint ? <p className="text-xs text-muted">{hint}</p> : null}
    </fieldset>
  );
}
