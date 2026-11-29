import type { Schemas } from "@repo/api-client";
import { AuthCard } from "@repo/ui/auth-card";
import { Status } from "@repo/ui/status";
import { formatDate, humanize } from "@repo/utils";
import type { Metadata } from "next";

export const metadata: Metadata = { title: "Verify a document" };

export default async function VerifyPage({
  params,
}: {
  params: Promise<{ code: string }>;
}) {
  const { code } = await params;
  const api = process.env.API_URL ?? "http://127.0.0.1:8000";
  const response = await fetch(
    `${api}/api/v1/public/verify/${encodeURIComponent(code)}`,
    { cache: "no-store" },
  );
  const data: Schemas["VerificationOut"] | null = response.ok
    ? await response.json()
    : null;
  const rows: [string, string][] = data
    ? [
        ["Document", humanize(data.kind)],
        ["Serial number", data.serial_no],
        ["Name", data.student],
        ["Program", data.program],
        ["Research title", data.title],
        ["Date of issue", formatDate(data.issued_on)],
      ]
    : [];
  return (
    <AuthCard title="Document verification">
      {data ? (
        <>
          <div>
            <Status value={data.valid ? "ISSUED" : "REVOKED"} />
            <p className="mt-2 text-sm">
              {data.valid
                ? "This document is valid."
                : "This document has been revoked and is not valid."}
            </p>
          </div>
          <dl className="grid gap-2 text-sm">
            {rows.map(([label, value]) => (
              <div key={label}>
                <dt className="text-muted">{label}</dt>
                <dd className="font-semibold">{value}</dd>
              </div>
            ))}
          </dl>
        </>
      ) : (
        <p role="alert" className="text-danger">
          {response.status === 429
            ? "Too many checks. Wait a minute."
            : "No document matches this code."}
        </p>
      )}
    </AuthCard>
  );
}
