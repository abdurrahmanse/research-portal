"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { errorMessage } from "@/lib/error-message";
import { useForm } from "react-hook-form";
import { api, unwrap } from "@repo/api-client";
import { Alert } from "@repo/ui/alert";
import { Button } from "@repo/ui/button";
import { PasswordField } from "@repo/ui/password-field";
import { TextField } from "@repo/ui/text-field";
import { loginSchema } from "@repo/validation";

export function LoginForm() {
  const router = useRouter();
  const [error, setError] = useState("");
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: "", password: "" },
  });

  const submit = handleSubmit(async (values) => {
    setError("");
    let result;
    try {
      result = await unwrap(api.POST("/api/v1/auth/login", { body: values }));
    } catch (failure) {
      setError(errorMessage(failure));
      return;
    }
    if (result.status === "code_required") {
      router.push("/two-factor");
      return;
    }
    // Trusted device: leave the auth zone with a full page load.
    window.location.assign("/");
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
      <PasswordField
        label="Password"

        autoComplete="current-password"
        error={errors.password?.message}
        {...register("password")}
      />
      <Link
        href="/forgot-password"
        className="justify-self-end text-sm text-link underline"
      >
        Forgot password?
      </Link>
      <Button type="submit" loading={isSubmitting}>
        Sign in
      </Button>
    </form>
  );
}
