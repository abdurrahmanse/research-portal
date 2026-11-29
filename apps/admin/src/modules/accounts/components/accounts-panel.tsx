"use client";

import { ROLE_LABELS, type Account, type AccountStatus } from "@repo/types";
import { Button } from "@repo/ui/button";
import { EmptyState, ErrorState, LoadingState } from "@repo/ui/states";
import { StatusBadge } from "@repo/ui/status-badge";
import { formatDate } from "@repo/utils";
import { useState } from "react";
import { errorMessage } from "@/lib/error-message";
import { useAccounts } from "../hooks";
import { ActionDialog, type PendingAction } from "./action-dialog";

const TABS = [
  { status: "PENDING_APPROVAL", label: "Pending", tone: "warning" },
  { status: "ACTIVE", label: "Active", tone: "success" },
  { status: "SUSPENDED", label: "Suspended", tone: "neutral" },
  { status: "REJECTED", label: "Rejected", tone: "danger" },
] as const;

const ACTIONS: Record<AccountStatus, PendingAction["kind"][]> = {
  PENDING_APPROVAL: ["approve", "reject"],
  ACTIVE: ["roles", "suspend"],
  SUSPENDED: ["reactivate"],
  REJECTED: ["approve"],
};

const LABELS = {
  approve: "Approve",
  roles: "Change roles",
  reject: "Reject",
  suspend: "Suspend",
  reactivate: "Reactivate",
};

function roleText(account: Account) {
  return account.roles.length
    ? account.roles.map((role) => ROLE_LABELS[role]).join(", ")
    : `Invited as ${ROLE_LABELS[account.proposed_role]}`;
}

export function AccountsPanel({ currentUserId }: { currentUserId: string }) {
  const [tab, setTab] = useState<(typeof TABS)[number]>(TABS[0]);
  const [action, setAction] = useState<PendingAction | null>(null);
  const query = useAccounts(tab.status);
  const accounts = query.data?.pages.flatMap((page) => page.items) ?? [];

  return (
    <section className="rounded-2xl bg-surface p-4 shadow-sm sm:p-6">
      <h1 className="text-2xl font-semibold">Accounts</h1>
      <div
        className="mt-4 flex flex-wrap gap-2"
        role="group"
        aria-label="Status"
      >
        {TABS.map((item) => (
          <Button
            key={item.status}
            variant={item === tab ? "primary" : "secondary"}
            aria-pressed={item === tab}
            onClick={() => setTab(item)}
          >
            {item.label}
          </Button>
        ))}
      </div>

      <div className="mt-4">
        {query.isPending ? <LoadingState /> : null}
        {query.isError ? (
          <ErrorState
            message={errorMessage(query.error)}
            onRetry={() => query.refetch()}
          />
        ) : null}
        {query.isSuccess && accounts.length === 0 ? (
          <EmptyState title={`No ${tab.label.toLowerCase()} accounts`} />
        ) : null}
        {accounts.length > 0 ? (
          <ul className="divide-y divide-border/30">
            {accounts.map((account) => (
              <li
                key={account.id}
                aria-label={account.email}
                className="flex flex-wrap items-center justify-between gap-3 py-3"
              >
                <div className="min-w-0">
                  <p className="font-semibold">{account.name}</p>
                  <p className="text-sm break-all text-muted">
                    {account.email}
                  </p>
                  <p className="text-sm text-muted">
                    {roleText(account)} · Registered{" "}
                    {formatDate(account.created_at)}
                  </p>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  <StatusBadge tone={tab.tone} label={tab.label} />
                  {account.id === currentUserId ? (
                    <span className="text-sm text-muted">Your account</span>
                  ) : (
                    ACTIONS[account.status].map((kind) => (
                      <Button
                        key={kind}
                        variant="secondary"
                        onClick={() => setAction({ kind, account })}
                      >
                        {LABELS[kind]}
                      </Button>
                    ))
                  )}
                </div>
              </li>
            ))}
          </ul>
        ) : null}
        {query.hasNextPage ? (
          <Button
            variant="secondary"
            className="mt-3"
            loading={query.isFetchingNextPage}
            onClick={() => query.fetchNextPage()}
          >
            Load more
          </Button>
        ) : null}
      </div>

      {action ? (
        <ActionDialog
          key={`${action.kind}-${action.account.id}`}
          action={action}
          onClose={() => setAction(null)}
        />
      ) : null}
    </section>
  );
}
