// Server components read from the API with the visitor's own session.
import type { Schemas } from "@repo/api-client";
import { appUrl } from "@repo/auth/server";
import { headers } from "next/headers";
import { redirect } from "next/navigation";

export type S = Schemas;

export async function load<T>(path: string): Promise<T> {
  const api = process.env.API_URL ?? "http://127.0.0.1:8000";
  const cookie = (await headers()).get("cookie") ?? "";
  const response = await fetch(`${api}/api/v1${path}`, {
    headers: { cookie },
    cache: "no-store",
  });
  if (response.status === 401) redirect(`${appUrl()}/auth/login`);
  if (!response.ok) throw new Error(`The API returned ${response.status}`);
  return response.json();
}
