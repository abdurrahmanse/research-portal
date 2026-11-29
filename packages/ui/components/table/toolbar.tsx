import type { Table } from "@tanstack/react-table";
import { Download, Search, X } from "lucide-react";
import { Button } from "../button";
import { ColumnMenu } from "./column-menu";
import { FacetFilter } from "./facet-filter";

export function Toolbar<T>({
  table,
  onExport,
}: {
  table: Table<T>;
  onExport: () => void;
}) {
  const { globalFilter, columnFilters } = table.getState();
  const filtered = Boolean(globalFilter) || columnFilters.length > 0;

  return (
    <div className="mb-3 flex flex-wrap items-center gap-2">
      <label className="flex min-h-10 min-w-0 flex-1 items-center gap-2 rounded-xl border border-border bg-surface px-3 sm:max-w-xs">
        <Search aria-hidden className="size-4 text-muted" />
        <input
          type="search"
          aria-label="Search this table"
          placeholder="Search this table"
          value={globalFilter ?? ""}
          onChange={(event) => table.setGlobalFilter(event.target.value)}
          className="w-full bg-transparent text-sm outline-none"
        />
      </label>
      {table
        .getAllLeafColumns()
        .filter((column) => column.columnDef.enableColumnFilter)
        .map((column) => (
          <FacetFilter key={column.id} column={column} />
        ))}
      {filtered ? (
        <Button
          variant="secondary"
          className="min-h-10"
          onClick={() => {
            table.resetColumnFilters();
            table.setGlobalFilter("");
          }}
        >
          <X aria-hidden className="size-4" /> Clear filters
        </Button>
      ) : null}
      <div className="ml-auto flex gap-2">
        <ColumnMenu table={table} />
        <Button variant="secondary" className="min-h-10" onClick={onExport}>
          <Download aria-hidden className="size-4" /> Export CSV
        </Button>
      </div>
    </div>
  );
}
