import { useEffect, useState } from "react";
import { Button } from "@repo/ui/button";

const COOLDOWN_SECONDS = 60;

/** `onResend` returns true when a request was accepted. */
export function ResendButton({
  onResend,
}: {
  onResend: () => Promise<boolean>;
}) {
  const [remaining, setRemaining] = useState(0);
  const [pending, setPending] = useState(false);

  useEffect(() => {
    if (remaining <= 0) return;
    const timer = setTimeout(() => setRemaining(remaining - 1), 1000);
    return () => clearTimeout(timer);
  }, [remaining]);

  async function resend() {
    setPending(true);
    const accepted = await onResend();
    setPending(false);
    if (accepted) setRemaining(COOLDOWN_SECONDS);
  }

  return (
    <Button
      variant="secondary"
      onClick={resend}
      loading={pending}
      disabled={remaining > 0}
    >
      {remaining > 0 ? `Resend in ${remaining}s` : "Resend code"}
    </Button>
  );
}
