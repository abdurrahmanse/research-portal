// Server components read from the API with the visitor's own session, so the
// API applies that user's permissions to everything shown.
import type { Schemas } from "@repo/api-client";
import { appUrl } from "@repo/auth/server";
import { headers } from "next/headers";
import { notFound, redirect } from "next/navigation";

export type S = Schemas;
type Query = Record<string, string | number | boolean | undefined | null>;

export async function load<T>(path: string, query: Query = {}): Promise<T> {
  const url = new URL(
    `/api/v1${path}`,
    process.env.API_URL ?? "http://127.0.0.1:8000",
  );
  for (const [key, value] of Object.entries(query)) {
    if (value !== undefined && value !== null && value !== "") {
      url.searchParams.set(key, String(value));
    }
  }
  const cookie = (await headers()).get("cookie") ?? "";
  const response = await fetch(url, { headers: { cookie }, cache: "no-store" });
  if (response.status === 401) redirect(`${appUrl()}/auth/login`);
  if (response.status === 404) notFound();
  if (!response.ok) throw new Error(`The API returned ${response.status}`);
  return response.json();
}

export type SearchParams = Promise<Record<string, string | undefined>>;

/** Every page of a cursor list, for views that must not stop at the first. */
export async function loadAll<T>(
  path: string,
  query: Query = {},
): Promise<T[]> {
  const items: T[] = [];
  let cursor: string | null = null;
  do {
    const page: { items: T[]; next_cursor: string | null } = await load(path, {
      ...query,
      limit: 100,
      cursor,
    });
    items.push(...page.items);
    cursor = page.next_cursor;
  } while (cursor);
  return items;
}
