import type { ComponentProps } from "react";
import { TextField } from "@repo/ui/text-field";
import { CODE_LENGTH } from "@repo/validation";

export function CodeField(
  props: Omit<ComponentProps<typeof TextField>, "label">,
) {
  return (
    <TextField
      label={`${CODE_LENGTH}-digit code`}
      inputMode="numeric"
      autoComplete="one-time-code"
      maxLength={CODE_LENGTH}
      className="text-center font-mono text-2xl tracking-[0.5em]"
      {...props}
    />
  );
}
