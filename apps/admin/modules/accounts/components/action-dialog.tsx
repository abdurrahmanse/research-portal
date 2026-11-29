"use client";

import type { Account, Role } from "@repo/types";
import { Button } from "@repo/ui/button";
import { Dialog } from "@repo/ui/dialog";
import { useState } from "react";
import { useAccountAction, type AccountAction } from "../hooks";
import { RoleChecklist } from "./role-checklist";

export interface PendingAction {
  kind: AccountAction["kind"];
  account: Account;
}

const COPY = {
  roles: {
    title: "Change roles",
    text: "Ended roles stay in the history. The person is signed out and told by email.",
    confirm: "Save roles",
  },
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
  const needsRoles = kind === "approve" || kind === "roles";
  const [roles, setRoles] = useState<Role[]>(
    kind === "roles" ? account.roles : [account.proposed_role],
  );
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
      {needsRoles ? (
        <RoleChecklist
          selected={roles}
          invitedAs={kind === "approve" ? account.proposed_role : undefined}
          onToggle={toggle}
        />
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
          disabled={needsRoles && roles.length === 0}
          onClick={() =>
            mutation.mutate(
              kind === "approve" || kind === "roles"
                ? { kind, account, roles }
                : { kind, account },
            )
          }
        >
          {copy.confirm}
        </Button>
      </div>
    </Dialog>
  );
}
