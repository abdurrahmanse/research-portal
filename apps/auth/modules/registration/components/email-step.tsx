"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { errorMessage } from "@/lib/error-message";
import { useForm } from "react-hook-form";
import { api, unwrap } from "@repo/api-client";
import { Alert } from "@repo/ui/alert";
import { Button } from "@repo/ui/button";
import { TextField } from "@repo/ui/text-field";
import { emailStepSchema } from "@repo/validation";

export function EmailStep({ onSent }: { onSent: (email: string) => void }) {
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
      await unwrap(api.POST("/api/v1/auth/register/code", { body: { email } }));
    } catch (failure) {
      setError(errorMessage(failure));
      return;
    }
    onSent(email);
  });

  return (
    <form onSubmit={submit} method="post" noValidate className="grid gap-4">
      {error ? <Alert>{error}</Alert> : null}
      <TextField
        label="University email"
        type="email"
        autoComplete="email"
        hint="Use the address your administrator approved."
        error={errors.email?.message}
        {...register("email")}
      />
      <Button type="submit" loading={isSubmitting}>
        Send verification code
      </Button>
    </form>
  );
}
