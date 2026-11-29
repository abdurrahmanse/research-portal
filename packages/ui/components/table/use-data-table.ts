"use client";

import {
  getCoreRowModel,
  getFacetedRowModel,
  getFacetedUniqueValues,
  getFilteredRowModel,
  getPaginationRowModel,
  getSortedRowModel,
  useReactTable,
  type ColumnDef,
} from "@tanstack/react-table";
import { useMemo } from "react";
import { PAGE_SIZES, type Column } from "./types";

/** Turns the small `Column` description into a TanStack table. */
export function useDataTable<T>(
  columns: Column<T>[],
  rows: T[],
  rowKey: (row: T) => string,
) {
  const definitions = useMemo<ColumnDef<T>[]>(
    () =>
      columns.map((column) => ({
        id: column.header,
        header: column.header,
        accessorFn: (row) => column.value?.(row) ?? "",
        cell: (context) => column.cell(context.row.original),
        enableSorting: Boolean(column.value),
        enableGlobalFilter: Boolean(column.value),
        enableColumnFilter: Boolean(column.filter),
        filterFn: "equalsString",
        sortingFn: "alphanumeric",
      })),
    [columns],
  );

  return useReactTable({
    data: rows,
    columns: definitions,
    getRowId: rowKey,
    initialState: {
      pagination: { pageSize: PAGE_SIZES[1] },
      columnVisibility: Object.fromEntries(
        columns.filter((c) => c.defaultHidden).map((c) => [c.header, false]),
      ),
    },
    globalFilterFn: "includesString",
    // Search every column that has a value, numbers included.
    getColumnCanGlobalFilter: (column) =>
      column.columnDef.enableGlobalFilter ?? false,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    getFilteredRowModel: getFilteredRowModel(),
    getPaginationRowModel: getPaginationRowModel(),
    getFacetedRowModel: getFacetedRowModel(),
    getFacetedUniqueValues: getFacetedUniqueValues(),
  });
}
