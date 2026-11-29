import type { ReactNode } from "react";

export function AuthCard({
  title,
  description,
  footer,
  children,
}: {
  title: string;
  description?: ReactNode;
  footer?: ReactNode;
  children: ReactNode;
}) {
  return (
    <main className="auth-backdrop grid min-h-dvh place-items-center px-4 py-10">
      <div className="w-full max-w-md">
        <p className="mb-6 text-center text-2xl font-bold text-navigation">
          Research Portal
          <span className="mx-auto mt-2 block h-0.5 w-12 bg-accent" />
        </p>
        <section className="glass rounded-2xl p-6 sm:p-8">
          <h1 className="text-2xl font-semibold">{title}</h1>
          {description ? (
            <p className="mt-1.5 text-sm text-muted">{description}</p>
          ) : null}
          <div className="mt-6 grid gap-4">{children}</div>
        </section>
        {footer ? (
          <div className="mt-5 text-center text-sm text-muted">{footer}</div>
        ) : null}
      </div>
    </main>
  );
}
