"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import {
  useInfiniteQuery,
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";
import { api, unwrap } from "@repo/api-client";
import { ROLE_LABELS, ROLES, type Invitation, type Role } from "@repo/types";
import { Button } from "@repo/ui/button";
import { EmptyState, ErrorState, LoadingState } from "@repo/ui/states";
import { StatusBadge } from "@repo/ui/status-badge";
import { TextField } from "@repo/ui/text-field";
import { formatDate } from "@repo/utils";
import { emailStepSchema } from "@repo/validation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { errorMessage } from "@/lib/error-message";

const STATES = {
  OPEN: { tone: "info", label: "Open" },
  REGISTERED: { tone: "success", label: "Registered" },
  EXPIRED: { tone: "warning", label: "Expired" },
  REVOKED: { tone: "neutral", label: "Revoked" },
} as const;

export function InvitationsPanel() {
  const client = useQueryClient();
  const refresh = () => client.invalidateQueries({ queryKey: ["invitations"] });
  const [role, setRole] = useState<Role>("FACULTY");
  const form = useForm({
    resolver: zodResolver(emailStepSchema),
    defaultValues: { email: "" },
  });

  const query = useInfiniteQuery({
    queryKey: ["invitations"],
    initialPageParam: null as string | null,
    queryFn: ({ pageParam }) =>
      unwrap(
        api.GET("/api/v1/admin/invitations", {
          params: { query: { cursor: pageParam } },
        }),
      ),
    getNextPageParam: (page) => page.next_cursor,
  });
  const create = useMutation({
    mutationFn: (email: string) =>
      unwrap(
        api.POST("/api/v1/admin/invitations", {
          body: { email, proposed_role: role },
        }),
      ),
    onSuccess: (item) => {
      form.reset();
      toast.success(`${item.email} can now register.`);
      return refresh();
    },
    onError: (error) => toast.error(errorMessage(error)),
  });
  const revoke = useMutation({
    mutationFn: (item: Invitation) =>
      unwrap(
        api.DELETE("/api/v1/admin/invitations/{invitation_id}", {
          params: { path: { invitation_id: item.id } },
        }),
      ),
    onSuccess: () => toast.success("Invitation revoked."),
    onError: (error) => toast.error(errorMessage(error)),
    onSettled: refresh,
  });
  const items = query.data?.pages.flatMap((page) => page.items) ?? [];

  return (
    <div className="grid gap-4">
      <section className="rounded-2xl bg-surface p-4 shadow-sm sm:p-6">
        <h1 className="text-2xl font-semibold">Invitations</h1>
        <p className="mt-1 text-sm text-muted">
          Only invited emails can register. The portal does not email the
          invitation: share the registration link yourself.
        </p>
        <form
          noValidate
          method="post"
          onSubmit={form.handleSubmit(({ email }) => create.mutate(email))}
          className="mt-4 grid items-start gap-3 sm:grid-cols-[1fr_16rem_auto]"
        >
          <TextField
            label="Faculty or staff email"
            type="email"
            error={form.formState.errors.email?.message}
            {...form.register("email")}
          />
          <label className="grid gap-1.5 text-sm font-medium">
            Proposed role
            <select
              value={role}
              onChange={(event) => setRole(event.target.value as Role)}
              className="min-h-11 rounded-xl border border-border bg-surface px-3"
            >
              {ROLES.map((item) => (
                <option key={item} value={item}>
                  {ROLE_LABELS[item]}
                </option>
              ))}
            </select>
          </label>
          <Button
            type="submit"
            className="sm:mt-6.5"
            loading={create.isPending}
          >
            Invite
          </Button>
        </form>
      </section>

      <section className="rounded-2xl bg-surface p-4 shadow-sm sm:p-6">
        {query.isPending ? <LoadingState /> : null}
        {query.isError ? (
          <ErrorState
            message={errorMessage(query.error)}
            onRetry={() => query.refetch()}
          />
        ) : null}
        {query.isSuccess && items.length === 0 ? (
          <EmptyState title="No invitations yet" />
        ) : null}
        <ul className="divide-y divide-border/30">
          {items.map((item) => (
            <li
              key={item.id}
              aria-label={item.email}
              className="flex flex-wrap items-center justify-between gap-3 py-3"
            >
              <div className="min-w-0">
                <p className="font-semibold break-all">{item.email}</p>
                <p className="text-sm text-muted">
                  {ROLE_LABELS[item.proposed_role]} · Expires{" "}
                  {formatDate(item.expires_at)}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <StatusBadge {...STATES[item.state]} />
                {item.state === "OPEN" || item.state === "EXPIRED" ? (
                  <Button
                    variant="secondary"
                    disabled={revoke.isPending}
                    onClick={() => revoke.mutate(item)}
                  >
                    Revoke
                  </Button>
                ) : null}
              </div>
            </li>
          ))}
        </ul>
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
      </section>
    </div>
  );
}
