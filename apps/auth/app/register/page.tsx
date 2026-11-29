import type { Metadata } from "next";
import Link from "next/link";
import { AuthCard } from "@repo/ui/auth-card";
import { redirectIfSignedIn } from "@/lib/redirect-if-signed-in";
import { RegisterFlow } from "@/modules/registration";

export const metadata: Metadata = { title: "Create account" };

export default async function RegisterPage() {
  await redirectIfSignedIn();

  return (
    <AuthCard
      title="Create your account"
      description="Teachers only, by invitation. Students cannot create accounts."
      footer={
        <>
          Already have an account?{" "}
          <Link href="/login" className="font-semibold text-link underline">
            Sign in
          </Link>
        </>
      }
    >
      <RegisterFlow />
    </AuthCard>
  );
}
