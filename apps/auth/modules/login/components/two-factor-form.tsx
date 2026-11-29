"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { errorMessage } from "@/lib/error-message";
import { useForm } from "react-hook-form";
import { api, unwrap } from "@repo/api-client";
import { Alert } from "@repo/ui/alert";
import { Button } from "@repo/ui/button";
import { CodeExpiry, CodeField, ResendButton } from "@/modules/shared";
import { twoFactorSchema } from "@repo/validation";

export function TwoFactorForm() {
  const [error, setError] = useState("");
  const [info, setInfo] = useState("");
  const [sentAt, setSentAt] = useState(0);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(twoFactorSchema),
    defaultValues: { code: "", trust_device: false },
  });

  const submit = handleSubmit(async (values) => {
    setError("");
    setInfo("");
    try {
      await unwrap(api.POST("/api/v1/auth/login/verify", { body: values }));
    } catch (failure) {
      setError(errorMessage(failure));
      return;
    }
    window.location.assign("/");
  });

  async function resend() {
    setError("");
    setInfo("");
    try {
      const result = await unwrap(api.POST("/api/v1/auth/login/code"));
      setInfo(result.message);
      setSentAt((n) => n + 1);
      return true;
    } catch (failure) {
      setError(errorMessage(failure));
      return false;
    }
  }

  return (
    <form onSubmit={submit} method="post" noValidate className="grid gap-4">
      {error ? <Alert>{error}</Alert> : null}
      {info ? <Alert tone="info">{info}</Alert> : null}
      <CodeField
        error={errors.code?.message}
        {...register("code")}
        onComplete={() => void submit()}
      />
      <CodeExpiry sentAt={sentAt} />
      <label className="flex items-start gap-2.5 text-sm">
        <input
          type="checkbox"
          className="mt-0.5 size-4"
          {...register("trust_device")}
        />
        <span>
          Trust this device for 30 days
          <span className="block text-xs text-muted">
            Do not use this on a shared computer.
          </span>
        </span>
      </label>
      <Button type="submit" loading={isSubmitting}>
        Verify and sign in
      </Button>
      <ResendButton onResend={resend} />
    </form>
  );
}
