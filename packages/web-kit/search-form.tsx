import { cn } from "@repo/utils";
import Form from "next/form";
import type { ReactNode } from "react";

/** A GET form that navigates without reloading the page. */
export function SearchForm({
  action,
  className,
  children,
}: {
  action: string;
  className?: string;
  children: ReactNode;
}) {
  return (
    <Form action={action} role="search" className={cn("flex gap-2", className)}>
      {children}
    </Form>
  );
}
