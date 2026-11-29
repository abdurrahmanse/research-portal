import type { Table } from "@tanstack/react-table";
import { Columns3 } from "lucide-react";

export function ColumnMenu<T>({ table }: { table: Table<T> }) {
  return (
    <details className="relative">
      <summary className="flex min-h-10 cursor-pointer list-none items-center gap-2 rounded-xl border border-border bg-surface px-3 text-sm">
        <Columns3 aria-hidden className="size-4" />
        Columns
      </summary>
      <div className="absolute right-0 z-20 mt-1 grid w-52 gap-1 rounded-xl border border-border bg-surface p-3 shadow-lg">
        {table.getAllLeafColumns().map((column) => (
          <label key={column.id} className="flex items-center gap-2 text-sm">
            <input
              type="checkbox"
              checked={column.getIsVisible()}
              // At least one column stays visible.
              disabled={
                column.getIsVisible() &&
                table.getVisibleLeafColumns().length === 1
              }
              onChange={column.getToggleVisibilityHandler()}
            />
            {column.id}
          </label>
        ))}
      </div>
    </details>
  );
}
