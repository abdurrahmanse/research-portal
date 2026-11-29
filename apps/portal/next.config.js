import process from "node:process";
import "../../scripts/web-env.mjs";
import { securityHeaders } from "../../scripts/security-headers.mjs";

const authAppUrl = process.env.AUTH_APP_URL ?? "http://localhost:3000";
const apiUrl = process.env.API_URL ?? "http://127.0.0.1:8000";
const adminAppUrl = process.env.ADMIN_APP_URL ?? "http://localhost:3002";

/** @type {import('next').NextConfig} */
const nextConfig = {
  poweredByHeader: false,
  headers: async () => securityHeaders,
  // The portal is the single public address: it forwards to the other services.
  async rewrites() {
    return [
      { source: "/auth", destination: `${authAppUrl}/auth` },
      { source: "/auth/:path+", destination: `${authAppUrl}/auth/:path+` },
      { source: "/admin", destination: `${adminAppUrl}/admin` },
      { source: "/admin/:path+", destination: `${adminAppUrl}/admin/:path+` },
      { source: "/api/:path+", destination: `${apiUrl}/api/:path+` },
    ];
  },
};

export default nextConfig;
