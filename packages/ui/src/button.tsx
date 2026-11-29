import { Slot } from "@radix-ui/react-slot";
import { cn } from "@repo/utils";
import { cva, type VariantProps } from "class-variance-authority";
import type { ComponentProps } from "react";

export const buttonVariants = cva(
  "inline-flex min-h-11 items-center justify-center gap-2 rounded-xl px-4 text-sm font-semibold transition-opacity focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary disabled:cursor-not-allowed disabled:opacity-60",
  {
    variants: {
      variant: {
        primary: "bg-primary text-white hover:opacity-90",
        secondary:
          "border border-border bg-surface text-foreground hover:bg-background",
        danger: "bg-danger text-white hover:opacity-90",
      },
    },
    defaultVariants: { variant: "primary" },
  },
);

type Props = ComponentProps<"button"> &
  VariantProps<typeof buttonVariants> & {
    asChild?: boolean;
    loading?: boolean;
  };

export function Button({
  variant,
  asChild = false,
  loading = false,
  disabled,
  className,
  children,
  type = "button",
  ...props
}: Props) {
  const classes = cn(buttonVariants({ variant }), className);
  if (asChild) {
    return (
      <Slot className={classes} {...props}>
        {children}
      </Slot>
    );
  }
  return (
    <button
      type={type}
      disabled={disabled || loading}
      aria-busy={loading}
      className={classes}
      {...props}
    >
      {loading ? "Please wait…" : children}
    </button>
  );
}
