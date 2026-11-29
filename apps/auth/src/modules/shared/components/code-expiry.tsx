import { Countdown } from "@repo/ui/countdown";
import { CODE_TTL_SECONDS } from "@repo/validation";

export function CodeExpiry({ sentAt = 0 }: { sentAt?: number }) {
  return (
    <Countdown
      seconds={CODE_TTL_SECONDS}
      restartKey={sentAt}
      label="The code expires in"
      expired="The code has expired. Request a new one."
    />
  );
}
