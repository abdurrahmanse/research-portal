import type { Table } from "@tanstack/react-table";
import { Button } from "../button";
import { PAGE_SIZES } from "./types";

export function Pagination<T>({ table }: { table: Table<T> }) {
  const { pageIndex, pageSize } = table.getState().pagination;
  const matching = table.getFilteredRowModel().rows.length;
  const total = table.getCoreRowModel().rows.length;
  const first = matching === 0 ? 0 : pageIndex * pageSize + 1;
  const last = Math.min(matching, (pageIndex + 1) * pageSize);

  return (
    <div className="mt-3 flex flex-wrap items-center justify-between gap-3 text-sm">
      <p role="status" className="text-muted">
        {first}–{last} of {matching}
        {matching === total ? "" : ` (filtered from ${total})`}
      </p>
      <div className="flex flex-wrap items-center gap-2">
        <label className="flex items-center gap-2 text-muted">
          Rows
          <select
            value={pageSize}
            onChange={(event) => table.setPageSize(Number(event.target.value))}
            className="min-h-9 rounded-lg border border-border bg-surface px-2"
          >
            {PAGE_SIZES.map((size) => (
              <option key={size} value={size}>
                {size}
              </option>
            ))}
          </select>
        </label>
        <span className="text-muted">
          Page {pageIndex + 1} of {Math.max(1, table.getPageCount())}
        </span>
        <Button
          variant="secondary"
          className="min-h-9"
          disabled={!table.getCanPreviousPage()}
          onClick={() => table.previousPage()}
        >
          Previous
        </Button>
        <Button
          variant="secondary"
          className="min-h-9"
          disabled={!table.getCanNextPage()}
          onClick={() => table.nextPage()}
        >
          Next
        </Button>
      </div>
    </div>
  );
}
