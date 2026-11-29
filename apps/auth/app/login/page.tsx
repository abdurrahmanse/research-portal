import type { Metadata } from "next";
import Link from "next/link";
import { Alert } from "@repo/ui/alert";
import { AuthCard } from "@repo/ui/auth-card";
import { redirectIfSignedIn } from "@/lib/redirect-if-signed-in";
import { LoginForm } from "@/modules/login";

export const metadata: Metadata = { title: "Sign in" };

const NOTICES: Record<string, string> = {
  registered:
    "Registration received. You can sign in after an administrator approves your account.",
  reset: "Your password has been changed. Sign in with the new one.",
};

export default async function LoginPage({
  searchParams,
}: {
  searchParams: Promise<{ notice?: string }>;
}) {
  await redirectIfSignedIn();
  const { notice = "" } = await searchParams;
  const message = Object.hasOwn(NOTICES, notice) ? NOTICES[notice] : undefined;

  return (
    <AuthCard
      title="Sign in"
      description="For approved university teachers."
      footer={
        <>
          Invited as a teacher?{" "}
          <Link href="/register" className="font-semibold text-link underline">
            Create your account
          </Link>
        </>
      }
    >
      {message ? <Alert tone="success">{message}</Alert> : null}
      <LoginForm />
    </AuthCard>
  );
}
