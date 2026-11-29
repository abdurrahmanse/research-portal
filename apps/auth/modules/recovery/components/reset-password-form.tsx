"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { errorMessage } from "@/lib/error-message";
import { useForm } from "react-hook-form";
import { api, unwrap } from "@repo/api-client";
import { Alert } from "@repo/ui/alert";
import { Button } from "@repo/ui/button";
import { PasswordField } from "@repo/ui/password-field";
import { TextField } from "@repo/ui/text-field";
import { CodeField } from "@/modules/shared";
import { readPendingEmail } from "../pending-email";
import { PASSWORD_MIN_LENGTH, resetPasswordSchema } from "@repo/validation";

export function ResetPasswordForm() {
  const router = useRouter();
  const [error, setError] = useState("");
  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(resetPasswordSchema),
    defaultValues: { email: "", code: "", password: "", confirmPassword: "" },
  });

  useEffect(() => {
    setValue("email", readPendingEmail());
  }, [setValue]);

  const submit = handleSubmit(async ({ email, code, password }) => {
    setError("");
    try {
      await unwrap(
        api.POST("/api/v1/auth/password/reset", {
          body: { email, code, password },
        }),
      );
    } catch (failure) {
      setError(errorMessage(failure));
      return;
    }
    router.push("/login?notice=reset");
  });

  return (
    <form onSubmit={submit} method="post" noValidate className="grid gap-4">
      {error ? <Alert>{error}</Alert> : null}
      <TextField
        label="University email"
        type="email"
        autoComplete="username"
        error={errors.email?.message}
        {...register("email")}
      />
      <CodeField error={errors.code?.message} {...register("code")} />
      <PasswordField
        label="New password"

        autoComplete="new-password"
        hint={`At least ${PASSWORD_MIN_LENGTH} characters, with a letter and a number.`}
        error={errors.password?.message}
        {...register("password")}
      />
      <PasswordField
        label="Confirm new password"

        autoComplete="new-password"
        error={errors.confirmPassword?.message}
        {...register("confirmPassword")}
      />
      <Button type="submit" loading={isSubmitting}>
        Change password
      </Button>
    </form>
  );
}
