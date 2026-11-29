"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { api, unwrap } from "@repo/api-client";
import { Button } from "@repo/ui/button";
import { TextField } from "@repo/ui/text-field";
import { profileSchema } from "@repo/validation";
import { errorMessage } from "@/lib/error-message";

export function ProfileForm({ name, email }: { name: string; email: string }) {
  const router = useRouter();
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting, isDirty },
    reset,
  } = useForm({
    resolver: zodResolver(profileSchema),
    defaultValues: { name },
  });

  const submit = handleSubmit(async (values) => {
    try {
      await unwrap(api.PATCH("/api/v1/auth/me", { body: values }));
      reset(values);
      toast.success("Profile saved.");
      router.refresh();
    } catch (failure) {
      toast.error(errorMessage(failure));
    }
  });

  return (
    <form
      onSubmit={submit}
      method="post"
      noValidate
      className="grid max-w-md gap-3"
    >
      <TextField
        label="Email"
        value={email}
        readOnly
        hint="Contact an administrator to change it."
      />
      <TextField
        label="Full name"
        autoComplete="name"
        error={errors.name?.message}
        {...register("name")}
      />
      <Button
        type="submit"
        loading={isSubmitting}
        disabled={!isDirty}
        className="justify-self-start"
      >
        Save profile
      </Button>
    </form>
  );
}
