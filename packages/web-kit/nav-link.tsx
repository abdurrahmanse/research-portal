"use client";

import type { LinkRenderer } from "@repo/ui/app-shell";
import Link from "next/link";

/**
 * Pages of the same app change without a reload. A link to another app (another
 * Next.js zone) must be a normal link, which loads that app.
 */
export const renderNavLink: LinkRenderer = ({ external, href, ...props }) =>
  external ? <a href={href} {...props} /> : <Link href={href} {...props} />;
