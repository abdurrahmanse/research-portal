import type { Metadata } from "next";
import Link from "next/link";
import { AuthCard } from "@repo/ui/auth-card";
import { TwoFactorForm } from "@/modules/login";

export const metadata: Metadata = { title: "Sign-in code" };

export default function TwoFactorPage() {
  return (
    <AuthCard
      title="Check your email"
      description="Enter the code we sent to finish signing in."
      footer={
        <Link href="/login" className="text-link underline">
          Start again
        </Link>
      }
    >
      <TwoFactorForm />
    </AuthCard>
  );
}
