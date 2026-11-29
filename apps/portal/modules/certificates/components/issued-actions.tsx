import type { S } from "@/lib/api";
import { RevokeAction } from "./revoke-action";

export function IssuedActions({
  item,
  canRevoke,
}: {
  item: S["IssuedOut"];
  canRevoke: boolean;
}) {
  return (
    <div className="grid justify-items-start gap-1.5">
      <a
        className="text-primary underline"
        href={`/api/v1/certificates/${item.id}/pdf`}
      >
        Download PDF
      </a>
      <a
        className="text-primary underline"
        href={`/verify/${item.verify_code}`}
      >
        Verification page
      </a>
      {canRevoke && item.status === "ISSUED" ? (
        <RevokeAction id={item.id} />
      ) : null}
    </div>
  );
}
