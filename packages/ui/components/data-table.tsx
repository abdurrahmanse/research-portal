"use client";

import { EmptyState } from "./states";
import { downloadCsv, toCsv } from "./table/export-csv";
import { Pagination } from "./table/pagination";
import { TableView } from "./table/table-view";
import { Toolbar } from "./table/toolbar";
import type { Column } from "./table/types";
import { useDataTable } from "./table/use-data-table";

export type { Column };

/**
 * Searching, filtering, sorting and paging happen in the browser, so give it
 * every row, not one page. Move these to the API when lists reach thousands.
 */
export function DataTable<T>({
  columns,
  rows,
  rowKey,
  empty,
  name = "export",
  plain = false,
}: {
  columns: Column<T>[];
  rows: T[];
  rowKey: (row: T) => string;
  empty: string;
  /** File name for the CSV export. */
  name?: string;
  /** For short supporting tables: no toolbar or paging. */
  plain?: boolean;
}) {
  const table = useDataTable(columns, rows, rowKey);
  if (rows.length === 0) return <EmptyState title={empty} />;
  if (plain) {
    table.getState().pagination.pageSize = rows.length;
    return <TableView table={table} />;
  }

  function exportRows() {
    // Every filtered row in its current order, visible columns only.
    const visible = new Set(table.getVisibleLeafColumns().map((c) => c.id));
    const chosen = columns.filter((c) => c.value && visible.has(c.header));
    const data = table
      .getSortedRowModel()
      .rows.map((row) => chosen.map((c) => c.value!(row.original)));
    downloadCsv(
      name,
      toCsv(
        chosen.map((c) => c.header),
        data,
      ),
    );
  }

  return (
    <div>
      <Toolbar table={table} onExport={exportRows} />
      <TableView table={table} />
      <Pagination table={table} />
    </div>
  );
}
