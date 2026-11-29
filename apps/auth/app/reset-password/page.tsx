import type { Metadata } from "next";
import Link from "next/link";
import { AuthCard } from "@repo/ui/auth-card";
import { ResetPasswordForm } from "@/modules/recovery";

export const metadata: Metadata = { title: "Reset password" };

export default function ResetPasswordPage() {
  return (
    <AuthCard
      title="Set a new password"
      description="If an account exists for your email, we have sent it a code."
      footer={
        <Link href="/forgot-password" className="text-link underline">
          Request another code
        </Link>
      }
    >
      <ResetPasswordForm />
    </AuthCard>
  );
}
