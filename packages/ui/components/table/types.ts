import type { ReactNode } from "react";

export interface Column<T> {
  header: string;
  cell: (row: T) => ReactNode;
  /** The plain value. Giving it makes the column sortable, searchable and exportable. */
  value?: (row: T) => string | number | null | undefined;
  /** Adds a drop-down filter with the column's distinct values. */
  filter?: boolean;
  /** Hidden until chosen from the Columns menu. */
  defaultHidden?: boolean;
}

export const PAGE_SIZES = [10, 25, 50, 100] as const;
