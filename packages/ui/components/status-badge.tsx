import { cn } from "@repo/utils";
import {
  CircleAlert,
  CircleCheck,
  CircleMinus,
  Clock,
  type LucideIcon,
} from "lucide-react";

type Tone = "success" | "warning" | "danger" | "info" | "neutral";

const TONES: Record<Tone, { className: string; icon: LucideIcon }> = {
  success: { className: "text-success border-success", icon: CircleCheck },
  warning: { className: "text-warning border-warning", icon: Clock },
  danger: { className: "text-danger border-danger", icon: CircleAlert },
  info: { className: "text-info border-info", icon: Clock },
  neutral: { className: "text-muted border-border", icon: CircleMinus },
};

/** Status is always text with an icon, never color alone. */
export function StatusBadge({ tone, label }: { tone: Tone; label: string }) {
  const { className, icon: Icon } = TONES[tone];
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border bg-surface px-2.5 py-0.5 text-xs font-semibold whitespace-nowrap",
        className,
      )}
    >
      <Icon aria-hidden className="size-3.5" />
      {label}
    </span>
  );
}
