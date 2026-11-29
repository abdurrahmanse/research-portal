import { Action } from "@/modules/shared";

export function RevokeAction({ id }: { id: string }) {
  return (
    <Action
      label="Revoke"
      variant="danger"
      title="Revoke this document"
      description="It stays on record and verification will show it as not valid."
      path={`/certificates/${id}/revocation`}
      success="Revoked."
      fields={[{ name: "reason", label: "Reason", type: "textarea" }]}
    />
  );
}
