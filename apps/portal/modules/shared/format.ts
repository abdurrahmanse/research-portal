import { formatDate, humanize } from "@repo/utils";

/** Missing history is shown as missing, never guessed. */
export const dateOrNone = (value: string | null | undefined) =>
  value ? formatDate(value) : "No record";

export const options = (values: readonly string[]) =>
  values.map((value) => ({ value, label: humanize(value) }));
