import { cn } from "@repo/utils";
import { useId, type ComponentProps, type ReactNode } from "react";

type Props = ComponentProps<"input"> & {
  label: string;
  error?: string;
  hint?: string;
  /** A control placed inside the right edge of the input. */
  trailing?: ReactNode;
};

export function TextField({
  label,
  error,
  hint,
  trailing,
  className = "",
  id,
  ...props
}: Props) {
  const generatedId = useId();
  const inputId = id ?? generatedId;
  const noteId = `${inputId}-note`;
  const note = error ?? hint;

  return (
    <div className="grid gap-1.5">
      <label htmlFor={inputId} className="text-sm font-medium">
        {label}
      </label>
      <div className="relative">
        <input
          id={inputId}
          aria-invalid={error ? true : undefined}
          aria-describedby={note ? noteId : undefined}
          className={cn(
            "min-h-11 w-full rounded-xl border border-border bg-surface px-3.5 text-base text-foreground read-only:text-muted focus-visible:outline-2 focus-visible:outline-offset-1 focus-visible:outline-primary aria-invalid:border-danger",
            trailing && "pr-12",
            className,
          )}
          {...props}
        />
        {trailing ? (
          <span className="absolute inset-y-0 right-1 flex items-center">
            {trailing}
          </span>
        ) : null}
      </div>
      {note ? (
        <p
          id={noteId}
          className={`text-xs ${error ? "text-danger" : "text-muted"}`}
        >
          {note}
        </p>
      ) : null}
    </div>
  );
}
