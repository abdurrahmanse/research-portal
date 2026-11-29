"use client";

import { ROLE_LABELS, ROLES, type Account, type Role } from "@repo/types";
import { Button } from "@repo/ui/button";
import { Dialog } from "@repo/ui/dialog";
import { useState } from "react";
import { useAccountAction, type AccountAction } from "../hooks";

export interface PendingAction {
  kind: AccountAction["kind"];
  account: Account;
}

const COPY = {
  approve: {
    title: "Approve account",
    text: "Confirm this person is faculty or staff, then choose their roles.",
    confirm: "Approve",
  },
  reject: {
    title: "Reject account",
    text: "They will not be able to sign in. They are told by email.",
    confirm: "Reject",
  },
  suspend: {
    title: "Suspend account",
    text: "All of their sessions and trusted devices end immediately.",
    confirm: "Suspend",
  },
  reactivate: {
    title: "Reactivate account",
    text: "They can sign in again with the roles they had.",
    confirm: "Reactivate",
  },
};

export function ActionDialog({
  action,
  onClose,
}: {
  action: PendingAction;
  onClose: () => void;
}) {
  const { kind, account } = action;
  const [roles, setRoles] = useState<Role[]>([account.proposed_role]);
  const mutation = useAccountAction(onClose);
  const copy = COPY[kind];

  const toggle = (role: Role) =>
    setRoles((current) =>
      current.includes(role)
        ? current.filter((item) => item !== role)
        : [...current, role],
    );

  return (
    <Dialog
      open
      onOpenChange={(open) => !open && onClose()}
      title={copy.title}
      description={`${account.name} (${account.email}). ${copy.text}`}
    >
      {kind === "approve" ? (
        <fieldset className="grid gap-2">
          <legend className="mb-2 text-sm font-semibold">Roles</legend>
          {ROLES.map((role) => (
            <label key={role} className="flex items-center gap-2.5 text-sm">
              <input
                type="checkbox"
                className="size-4"
                checked={roles.includes(role)}
                onChange={() => toggle(role)}
              />
              {ROLE_LABELS[role]}
              {role === account.proposed_role ? (
                <span className="text-xs text-muted">(invited as)</span>
              ) : null}
            </label>
          ))}
        </fieldset>
      ) : null}
      <div className="flex justify-end gap-2">
        <Button variant="secondary" onClick={onClose}>
          Cancel
        </Button>
        <Button
          variant={
            kind === "reject" || kind === "suspend" ? "danger" : "primary"
          }
          loading={mutation.isPending}
          disabled={kind === "approve" && roles.length === 0}
          onClick={() =>
            mutation.mutate(
              kind === "approve" ? { kind, account, roles } : { kind, account },
            )
          }
        >
          {copy.confirm}
        </Button>
      </div>
    </Dialog>
  );
}
