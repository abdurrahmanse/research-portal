"use client";

import { useState } from "react";
import { toast } from "sonner";
import { api, unwrap } from "@repo/api-client";
import { Button } from "@repo/ui/button";
import { Dialog } from "@repo/ui/dialog";
import { errorMessage } from "@/lib/error-message";

export function SignOutEverywhere() {
  const [open, setOpen] = useState(false);
  const [pending, setPending] = useState(false);

  async function confirm() {
    setPending(true);
    try {
      await unwrap(api.POST("/api/v1/auth/me/sign-out-everywhere"));
      window.location.assign("/auth/login");
    } catch (failure) {
      setPending(false);
      toast.error(errorMessage(failure));
    }
  }

  return (
    <>
      <Button
        variant="danger"
        onClick={() => setOpen(true)}
        className="justify-self-start"
      >
        Sign out everywhere
      </Button>
      <Dialog
        open={open}
        onOpenChange={setOpen}
        title="Sign out everywhere"
        description="Every session, including this one, ends and trusted devices are forgotten."
      >
        <div className="flex justify-end gap-2">
          <Button variant="secondary" onClick={() => setOpen(false)}>
            Cancel
          </Button>
          <Button variant="danger" loading={pending} onClick={confirm}>
            Sign out everywhere
          </Button>
        </div>
      </Dialog>
    </>
  );
}
