import process from "node:process";
import "../../scripts/web-env.mjs";
import { securityHeaders } from "../../scripts/security-headers.mjs";

const appUrl = process.env.APP_URL ?? "http://localhost:3001";
const gateway = new URL(appUrl);
const ownPort = "localhost:3002";

/** @type {import('next').NextConfig} */
const nextConfig = {
  poweredByHeader: false,
  // Served under /admin on the portal's domain (Next.js Multi-Zones).
  basePath: "/admin",
  headers: async () => securityHeaders,
  async redirects() {
    return [
      {
        source: "/",
        destination: `${appUrl}/admin`,
        basePath: false,
        permanent: false,
      },
      // In development, opening this app's port directly cannot reach the API.
      // Gateway requests are forwarded with the gateway as the original host.
      ...(gateway.hostname === "localhost"
        ? [
            {
              source: "/:path*",
              has: [{ type: "header", key: "host", value: ownPort }],
              missing: [{ type: "header", key: "x-forwarded-host", value: gateway.host }],
              destination: `${appUrl}/admin/:path*`,
              permanent: false,
            },
          ]
        : []),
    ];
  },
};

export default nextConfig;
