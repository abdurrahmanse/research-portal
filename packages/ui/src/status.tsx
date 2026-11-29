import { humanize } from "@repo/utils";
import { StatusBadge } from "./status-badge";

const SUCCESS = [
  "ACTIVE_OK",
  "APPROVED",
  "COMPLETED",
  "PASSED",
  "PUBLISHED",
  "ISSUED",
  "GRADUATED",
  "ACCEPTED",
];
const WARNING = [
  "REVISION_REQUIRED",
  "ON_HOLD",
  "CONDITIONAL",
  "CORRECTIONS",
  "UNVERIFIED",
];
const DANGER = [
  "REJECTED",
  "REVOKED",
  "DISCONTINUED",
  "WITHDRAWN",
  "CANCELLED",
];
const INFO = [
  "ACTIVE",
  "OPEN",
  "SUBMITTED",
  "UNDER_REVIEW",
  "UNDER_EXAMINATION",
  "SCHEDULED",
  "ENROLLED",
];

export function Status({ value }: { value: string }) {
  const tone = SUCCESS.includes(value)
    ? "success"
    : WARNING.includes(value)
      ? "warning"
      : DANGER.includes(value)
        ? "danger"
        : INFO.includes(value)
          ? "info"
          : "neutral";
  return <StatusBadge tone={tone} label={humanize(value)} />;
}
