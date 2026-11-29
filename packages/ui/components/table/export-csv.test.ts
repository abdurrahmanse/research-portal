import { describe, expect, it } from "vitest";
import { toCsv } from "./export-csv";

describe("toCsv", () => {
  it("quotes text and doubles inner quotes", () => {
    expect(toCsv(["Name"], [['A "quoted", name']])).toBe(
      '"Name"\r\n"A ""quoted"", name"',
    );
  });

  it("stops text from running as a spreadsheet formula", () => {
    expect(toCsv(["T"], [["=HYPERLINK(1)"], ["@cmd"]])).toBe(
      '"T"\r\n"\'=HYPERLINK(1)"\r\n"\'@cmd"',
    );
  });

  it("keeps numbers as numbers and missing values empty", () => {
    expect(toCsv(["N", "M"], [[-3, null]])).toBe('"N","M"\r\n-3,""');
  });
});
