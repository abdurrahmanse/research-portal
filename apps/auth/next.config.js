import process from "node:process";
import "../../scripts/web-env.mjs";
import { securityHeaders } from "../../scripts/security-headers.mjs";

const appUrl = process.env.APP_URL ?? "http://localhost:3001";

/** @type {import('next').NextConfig} */
const nextConfig = {
  poweredByHeader: false,
  // Served under /auth on the portal's domain (Next.js Multi-Zones).
  basePath: "/auth",
  headers: async () => securityHeaders,
  // Only the gateway address works: send misplaced requests there.
  async redirects() {
    return [
      // This app's own port, outside /auth.
      {
        source: "/",
        destination: appUrl,
        basePath: false,
        permanent: false,
      },
      {
        source: "/:path((?!auth(?:/|$)|_next/).+)",
        destination: `${appUrl}/:path`,
        basePath: false,
        permanent: false,
      },
      // /auth/admin belongs to the admin app.
      {
        source: "/auth/admin/:path*",
        destination: `${appUrl}/admin/:path*`,
        basePath: false,
        permanent: false,
      },
    ];
  },
};

export default nextConfig;
