import type { Metadata } from "next";
import Link from "next/link";
import { AuthCard } from "@repo/ui/auth-card";
import { ForgotPasswordForm } from "@/modules/recovery";

export const metadata: Metadata = { title: "Forgot password" };

export default function ForgotPasswordPage() {
  return (
    <AuthCard
      title="Forgot your password?"
      description="We will email you a code to set a new one."
      footer={
        <Link href="/login" className="text-link underline">
          Back to sign in
        </Link>
      }
    >
      <ForgotPasswordForm />
    </AuthCard>
  );
}
