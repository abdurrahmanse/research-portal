"use client";

import { useState } from "react";
import { api, unwrap } from "@repo/api-client";
import { Button } from "@repo/ui/button";

export function SignOutButton({ className }: { className?: string }) {
  const [pending, setPending] = useState(false);
  const [failed, setFailed] = useState(false);

  async function signOut() {
    setPending(true);
    setFailed(false);
    try {
      await unwrap(api.POST("/api/v1/auth/logout"));
      window.location.assign("/auth/login");
    } catch {
      setPending(false);
      setFailed(true);
    }
  }

  return (
    <Button
      variant="secondary"
      className={className}
      onClick={signOut}
      loading={pending}
    >
      {failed ? "Sign out failed, retry" : "Sign out"}
    </Button>
  );
}
