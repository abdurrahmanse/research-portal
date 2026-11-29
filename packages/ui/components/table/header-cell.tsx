import { flexRender, type Header } from "@tanstack/react-table";
import { ArrowDown, ArrowUp, ArrowUpDown } from "lucide-react";

const ARIA = { asc: "ascending", desc: "descending" } as const;

export function HeaderCell<T>({ header }: { header: Header<T, unknown> }) {
  const label = flexRender(header.column.columnDef.header, header.getContext());
  const sorted = header.column.getIsSorted();
  const Icon =
    sorted === "asc" ? ArrowUp : sorted === "desc" ? ArrowDown : ArrowUpDown;

  return (
    <th
      scope="col"
      aria-sort={sorted ? ARIA[sorted] : undefined}
      className="px-2 py-2 font-semibold"
    >
      {header.column.getCanSort() ? (
        <button
          type="button"
          onClick={header.column.getToggleSortingHandler()}
          className="inline-flex items-center gap-1 font-semibold hover:text-foreground"
        >
          {label}
          <Icon
            aria-hidden
            className={sorted ? "size-3.5" : "size-3.5 opacity-40"}
          />
        </button>
      ) : (
        label
      )}
    </th>
  );
}
