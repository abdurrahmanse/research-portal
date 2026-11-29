import type { S } from "@/lib/api";
import { formatDate } from "@repo/utils";

export function VersionList({ versions }: { versions: S["VersionOut"][] }) {
  return (
    <ul>
      {versions.map((v) => (
        <li key={v.id}>
          <a
            className="text-primary underline"
            href={`/api/v1/documents/versions/${v.id}/file`}
          >
            Version {v.version_no}
          </a>{" "}
          <span className="text-xs text-muted">
            {Math.ceil(v.size_bytes / 1024)} KB · {v.uploaded_by} ·{" "}
            {formatDate(v.created_at)}
          </span>
        </li>
      ))}
    </ul>
  );
}
