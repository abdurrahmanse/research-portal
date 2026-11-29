// Server components only. These guard the UI; the API checks every request again.
import { headers } from "next/headers";
import { redirect } from "next/navigation";
import { cache } from "react";
import { createApiClient } from "@repo/api-client";
import type { Permission, User } from "@repo/types";

const apiUrl = () => process.env.API_URL ?? "http://127.0.0.1:8000";
export const appUrl = () => process.env.APP_URL ?? "http://localhost:3001";

async function fetchUser() {
  const cookie = (await headers()).get("cookie") ?? "";
  return createApiClient(apiUrl()).GET("/api/v1/auth/me", {
    headers: { cookie },
    cache: "no-store",
  });
}

/** The signed-in user, or null. An unreachable API also gives null. */
export const getCurrentUser = cache(async (): Promise<User | null> => {
  const result = await fetchUser().catch(() => null);
  return result?.data ?? null;
});

/** Redirects to sign-in. An outage throws, so it never looks like a sign-out. */
export const requireUser = cache(async (): Promise<User> => {
  const { data, response } = await fetchUser();
  if (response.status === 401) redirect(`${appUrl()}/auth/login`);
  if (!data) throw new Error(`The API returned ${response.status}`);
  return data;
});

export async function requirePermission(permission: Permission) {
  const user = await requireUser();
  // An absolute URL leaves the current zone.
  if (!user.permissions.includes(permission)) redirect(appUrl());
  return user;
}

export async function requireAnyPermission(permissions: readonly Permission[]) {
  const user = await requireUser();
  if (!permissions.some((p) => user.permissions.includes(p)))
    redirect(appUrl());
  return user;
}
