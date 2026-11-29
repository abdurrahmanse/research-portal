import { requireAnyPermission } from "@repo/auth/server";
import { ADMIN_PERMISSIONS } from "@repo/types";
import { Providers } from "@repo/ui/providers";
import type { Metadata } from "next";
import { Inter } from "next/font/google";
import { AdminShell } from "@/modules/shell";
import "./globals.css";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });

export const metadata: Metadata = {
  title: { default: "Administration", template: "%s | Research Portal" },
  robots: { index: false, follow: false },
};

export default async function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  const user = await requireAnyPermission(ADMIN_PERMISSIONS);
  return (
    <html lang="en" className={inter.variable}>
      <body>
        <Providers>
          <AdminShell user={user}>{children}</AdminShell>
        </Providers>
      </body>
    </html>
  );
}
