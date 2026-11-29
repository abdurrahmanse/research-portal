import type { ReactNode } from "react";

const TONES = {
  error: "border-danger text-danger",
  success: "border-success text-success",
  info: "border-border text-muted",
};

export function Alert({
  tone = "error",
  children,
}: {
  tone?: keyof typeof TONES;
  children: ReactNode;
}) {
  return (
    <div
      role={tone === "error" ? "alert" : "status"}
      className={`rounded-xl border bg-surface px-3.5 py-2.5 text-sm ${TONES[tone]}`}
    >
      {children}
    </div>
  );
}
