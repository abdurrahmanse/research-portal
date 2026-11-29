import type { ReactNode } from "react";

export interface NavItem {
  label: string;
  /** Omitted while the module is not built yet. */
  href?: string;
  current?: boolean;
  /** Belongs to another app, so it needs a full page load. */
  external?: boolean;
}

export type LinkRenderer = (props: {
  href: string;
  external?: boolean;
  className: string;
  "aria-current"?: "page";
  children: ReactNode;
}) => ReactNode;
