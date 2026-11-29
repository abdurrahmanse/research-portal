"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { errorMessage } from "@/lib/error-message";
import { useForm } from "react-hook-form";
import { api, unwrap } from "@repo/api-client";
import { Alert } from "@repo/ui/alert";
import { Button } from "@repo/ui/button";
import { TextField } from "@repo/ui/text-field";
import { rememberEmail } from "../pending-email";
import { emailStepSchema } from "@repo/validation";

export function ForgotPasswordForm() {
  const router = useRouter();
  const [error, setError] = useState("");
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(emailStepSchema),
    defaultValues: { email: "" },
  });

  const submit = handleSubmit(async ({ email }) => {
    setError("");
    try {
      await unwrap(api.POST("/api/v1/auth/password/code", { body: { email } }));
    } catch (failure) {
      setError(errorMessage(failure));
      return;
    }
    rememberEmail(email);
    router.push("/reset-password");
  });

  return (
    <form onSubmit={submit} method="post" noValidate className="grid gap-4">
      {error ? <Alert>{error}</Alert> : null}
      <TextField
        label="University email"
        type="email"
        autoComplete="email"
        error={errors.email?.message}
        {...register("email")}
      />
      <Button type="submit" loading={isSubmitting}>
        Send code
      </Button>
    </form>
  );
}
