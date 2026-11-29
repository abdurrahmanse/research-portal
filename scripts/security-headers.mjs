// Security headers for every web app. `next dev` needs eval and a websocket.
import process from "node:process";

const dev = process.env.NODE_ENV !== "production";

// Next.js emits inline bootstrap scripts, so 'unsafe-inline' remains. A
// per-request nonce would remove it.
const policy = [
  "default-src 'self'",
  `script-src 'self' 'unsafe-inline'${dev ? " 'unsafe-eval'" : ""}`,
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data:",
  "font-src 'self'",
  `connect-src 'self'${dev ? " ws: wss:" : ""}`,
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'",
].join("; ");

export const securityHeaders = [
  {
    source: "/:path*",
    headers: [
      { key: "Content-Security-Policy", value: policy },
      { key: "X-Frame-Options", value: "DENY" },
      { key: "X-Content-Type-Options", value: "nosniff" },
      { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
      { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
      // Browsers ignore this over plain HTTP.
      ...(dev ? [] : [{ key: "Strict-Transport-Security", value: "max-age=31536000" }]),
    ],
  },
];
