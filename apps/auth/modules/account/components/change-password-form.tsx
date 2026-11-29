"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm, useWatch } from "react-hook-form";
import { toast } from "sonner";
import { api, unwrap } from "@repo/api-client";
import { Alert } from "@repo/ui/alert";
import { Button } from "@repo/ui/button";
import { PasswordChecklist } from "@repo/ui/password-checklist";
import { PasswordField } from "@repo/ui/password-field";
import { changePasswordSchema, passwordRules } from "@repo/validation";
import { errorMessage } from "@/lib/error-message";

const EMPTY = { current_password: "", password: "", confirmPassword: "" };

export function ChangePasswordForm({ onChanged }: { onChanged: () => void }) {
  const [error, setError] = useState("");
  const {
    register,
    handleSubmit,
    control,
    reset,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(changePasswordSchema),
    defaultValues: EMPTY,
  });
  const password = useWatch({ control, name: "password" });

  const submit = handleSubmit(async (values) => {
    setError("");
    try {
      await unwrap(
        api.POST("/api/v1/auth/me/password", {
          body: {
            current_password: values.current_password,
            new_password: values.password,
          },
        }),
      );
    } catch (failure) {
      setError(errorMessage(failure));
      return;
    }
    reset(EMPTY);
    toast.success("Password changed. Other devices were signed out.");
    onChanged();
  });

  return (
    <form
      onSubmit={submit}
      method="post"
      noValidate
      className="grid max-w-md gap-3"
    >
      {error ? <Alert>{error}</Alert> : null}
      <PasswordField
        label="Current password"
        autoComplete="current-password"
        error={errors.current_password?.message}
        {...register("current_password")}
      />
      <PasswordField
        label="New password"
        autoComplete="new-password"
        error={errors.password?.message}
        {...register("password")}
      />
      <PasswordChecklist rules={passwordRules(password)} />
      <PasswordField
        label="Confirm new password"
        autoComplete="new-password"
        error={errors.confirmPassword?.message}
        {...register("confirmPassword")}
      />
      <Button
        type="submit"
        loading={isSubmitting}
        className="justify-self-start"
      >
        Change password
      </Button>
    </form>
  );
}
