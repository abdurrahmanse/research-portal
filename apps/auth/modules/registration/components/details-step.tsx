"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { errorMessage } from "@/lib/error-message";
import { useForm } from "react-hook-form";
import { api, unwrap } from "@repo/api-client";
import { Alert } from "@repo/ui/alert";
import { Button } from "@repo/ui/button";
import { PasswordField } from "@repo/ui/password-field";
import { TextField } from "@repo/ui/text-field";
import { CodeField, ResendButton } from "@/modules/shared";
import { PASSWORD_MIN_LENGTH, registerSchema } from "@repo/validation";

export function DetailsStep({
  email,
  onChangeEmail,
}: {
  email: string;
  onChangeEmail: () => void;
}) {
  const router = useRouter();
  const [error, setError] = useState("");
  const [info, setInfo] = useState(
    "If this email is approved for teacher access, a code is on its way.",
  );
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(registerSchema),
    defaultValues: { code: "", name: "", password: "", confirmPassword: "" },
  });

  const submit = handleSubmit(async ({ code, name, password }) => {
    setError("");
    try {
      await unwrap(
        api.POST("/api/v1/auth/register", {
          body: { email, code, name, password },
        }),
      );
    } catch (failure) {
      setError(errorMessage(failure));
      return;
    }
    router.push("/login?notice=registered");
  });

  async function resend() {
    setError("");
    try {
      const result = await unwrap(
        api.POST("/api/v1/auth/register/code", { body: { email } }),
      );
      setInfo(result.message);
      return true;
    } catch (failure) {
      setError(errorMessage(failure));
      return false;
    }
  }

  return (
    <form onSubmit={submit} method="post" noValidate className="grid gap-4">
      {error ? <Alert>{error}</Alert> : null}
      <Alert tone="info">{info}</Alert>
      <TextField
        label="University email"
        type="email"
        autoComplete="username"
        value={email}
        readOnly
      />
      <button
        type="button"
        onClick={onChangeEmail}
        className="justify-self-end text-sm text-link underline"
      >
        Use a different email
      </button>
      <CodeField error={errors.code?.message} {...register("code")} />
      <TextField
        label="Full name"
        autoComplete="name"
        error={errors.name?.message}
        {...register("name")}
      />
      <PasswordField
        label="Password"

        autoComplete="new-password"
        hint={`At least ${PASSWORD_MIN_LENGTH} characters, with a letter and a number.`}
        error={errors.password?.message}
        {...register("password")}
      />
      <PasswordField
        label="Confirm password"

        autoComplete="new-password"
        error={errors.confirmPassword?.message}
        {...register("confirmPassword")}
      />
      <Button type="submit" loading={isSubmitting}>
        Create account
      </Button>
      <ResendButton onResend={resend} />
    </form>
  );
}
