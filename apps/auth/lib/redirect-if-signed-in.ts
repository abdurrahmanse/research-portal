import { redirect } from "next/navigation";
import { appUrl, getCurrentUser } from "@repo/auth/server";

export async function redirectIfSignedIn() {
  // An absolute URL leaves this zone; a relative one would stay under /auth.
  if (await getCurrentUser()) redirect(appUrl());
}
