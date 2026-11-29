// A cell starting with these is run as a formula by spreadsheet programs.
const FORMULA = /^[=+\-@\t\r]/;

function escape(value: string | number | null | undefined) {
  if (typeof value === "number") return String(value);
  const text = value ?? "";
  const safe = FORMULA.test(text) ? `'${text}` : text;
  return `"${safe.replaceAll('"', '""')}"`;
}

export function toCsv(
  headers: string[],
  rows: (string | number | null | undefined)[][],
) {
  return [headers, ...rows]
    .map((row) => row.map(escape).join(","))
    .join("\r\n");
}

export function downloadCsv(fileName: string, csv: string) {
  // The byte order mark makes spreadsheet programs read UTF-8 correctly.
  const url = URL.createObjectURL(
    new Blob(["﻿", csv], { type: "text/csv;charset=utf-8" }),
  );
  const link = document.createElement("a");
  link.href = url;
  link.download = `${fileName}.csv`;
  link.click();
  URL.revokeObjectURL(url);
}
