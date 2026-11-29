import { flexRender, type Table } from "@tanstack/react-table";
import { HeaderCell } from "./header-cell";

export function TableView<T>({ table }: { table: Table<T> }) {
  const rows = table.getRowModel().rows;
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[36rem] text-left text-sm">
        <thead>
          {table.getHeaderGroups().map((group) => (
            <tr key={group.id} className="border-b border-border/50 text-muted">
              {group.headers.map((header) => (
                <HeaderCell key={header.id} header={header} />
              ))}
            </tr>
          ))}
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr
              key={row.id}
              className="border-b border-border/20 align-top hover:bg-background/70"
            >
              {row.getVisibleCells().map((cell) => (
                <td key={cell.id} className="px-2 py-2.5">
                  {flexRender(cell.column.columnDef.cell, cell.getContext())}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length === 0 ? (
        <p className="py-8 text-center text-sm text-muted">
          No rows match these filters.
        </p>
      ) : null}
    </div>
  );
}
