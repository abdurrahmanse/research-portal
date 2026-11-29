// @vitest-environment jsdom
import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";
import { DataTable, type Column } from "./data-table";

afterEach(cleanup);

interface Row {
  id: string;
  name: string;
  program: string;
}

const rows: Row[] = Array.from({ length: 30 }, (_, n) => ({
  id: String(n),
  name: `Student ${String(n).padStart(2, "0")}`,
  program: n % 3 === 0 ? "BSC" : "MSC",
}));
const columns: Column<Row>[] = [
  { header: "Name", cell: (r) => r.name, value: (r) => r.name },
  {
    header: "Program",
    cell: (r) => r.program,
    value: (r) => r.program,
    filter: true,
  },
];

const table = () => (
  <DataTable columns={columns} rows={rows} rowKey={(r) => r.id} empty="None" />
);
const bodyRows = () =>
  within(screen.getAllByRole("rowgroup")[1]!).queryAllByRole("row");
const summary = () => screen.getByRole("status").textContent;

describe("DataTable", () => {
  it("pages the rows and moves between pages", async () => {
    render(table());
    expect(bodyRows()).toHaveLength(25);
    expect(summary()).toContain("1–25 of 30");

    await userEvent.click(screen.getByRole("button", { name: "Next" }));
    expect(bodyRows()).toHaveLength(5);
  });

  it("filters by a column value and by search, then clears", async () => {
    render(table());
    await userEvent.selectOptions(
      screen.getByLabelText("Filter by Program"),
      "BSC",
    );
    expect(summary()).toContain("of 10 (filtered from 30)");

    await userEvent.type(
      screen.getByLabelText("Search this table"),
      "Student 03",
    );
    expect(bodyRows()).toHaveLength(1);

    await userEvent.click(
      screen.getByRole("button", { name: /Clear filters/ }),
    );
    expect(summary()).toContain("of 30");
  });

  it("sorts from a header and announces the direction", async () => {
    render(table());
    const header = screen.getByRole("button", { name: /Name/ });
    await userEvent.click(header);
    await userEvent.click(header);

    expect(bodyRows()[0]!.textContent).toContain("Student 29");
    expect(header.closest("th")!.getAttribute("aria-sort")).toBe("descending");
  });
});
