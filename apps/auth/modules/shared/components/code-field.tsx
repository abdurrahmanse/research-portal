import type { ChangeEvent, ComponentProps } from "react";
import { TextField } from "@repo/ui/text-field";
import { CODE_LENGTH, digitsOnly } from "@repo/validation";

type Props = Omit<ComponentProps<typeof TextField>, "label"> & {
  /** Called once all digits are present, for example to submit the form. */
  onComplete?: () => void;
};

export function CodeField({ onChange, onComplete, ...props }: Props) {
  function handle(event: ChangeEvent<HTMLInputElement>) {
    event.target.value = digitsOnly(event.target.value);
    void onChange?.(event);
    if (event.target.value.length === CODE_LENGTH) onComplete?.();
  }

  return (
    <TextField
      label={`${CODE_LENGTH}-digit code`}
      inputMode="numeric"
      autoComplete="one-time-code"
      className="text-center font-mono text-2xl tracking-[0.5em]"
      onChange={handle}
      {...props}
    />
  );
}
