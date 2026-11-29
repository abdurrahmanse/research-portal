import { cn } from "@repo/utils";
import Link from "next/link";

export function Tabs({
  base,
  active,
  tabs,
}: {
  base: string;
  active: string;
  tabs: [string, string][];
}) {
  return (
    <nav aria-label="Sections" className="mb-4 flex flex-wrap gap-1">
      {tabs.map(([key, label]) => (
        <Link
          key={key}
          href={`${base}?tab=${key}`}
          aria-current={key === active ? "page" : undefined}
          className={cn(
            "rounded-lg border border-border/40 bg-surface px-3 py-2 text-sm font-medium",
            key === active && "border-primary bg-primary text-white",
          )}
        >
          {label}
        </Link>
      ))}
    </nav>
  );
}
