"use client";

import {
  useInfiniteQuery,
  useMutation,
  useQueryClient,
} from "@tanstack/react-query";
import { api, unwrap } from "@repo/api-client";
import type { Account, AccountStatus, Role } from "@repo/types";
import { toast } from "sonner";
import { errorMessage } from "@/lib/error-message";

export function useAccounts(status: AccountStatus) {
  return useInfiniteQuery({
    queryKey: ["accounts", status],
    initialPageParam: null as string | null,
    queryFn: ({ pageParam }) =>
      unwrap(
        api.GET("/api/v1/admin/accounts", {
          params: { query: { status, cursor: pageParam } },
        }),
      ),
    getNextPageParam: (page) => page.next_cursor,
  });
}

export type AccountAction =
  | { kind: "approve" | "roles"; account: Account; roles: Role[] }
  | { kind: "reject" | "suspend" | "reactivate"; account: Account };

function send(action: AccountAction) {
  const params = { path: { account_id: action.account.id } };
  switch (action.kind) {
    case "approve":
      return unwrap(
        api.POST("/api/v1/admin/accounts/{account_id}/approval", {
          params,
          body: { roles: action.roles },
        }),
      );
    case "roles":
      return unwrap(
        api.PUT("/api/v1/admin/accounts/{account_id}/roles", {
          params,
          body: { roles: action.roles },
        }),
      );
    case "reject":
      return unwrap(
        api.POST("/api/v1/admin/accounts/{account_id}/rejection", { params }),
      );
    case "suspend":
      return unwrap(
        api.POST("/api/v1/admin/accounts/{account_id}/suspension", { params }),
      );
    case "reactivate":
      return unwrap(
        api.DELETE("/api/v1/admin/accounts/{account_id}/suspension", {
          params,
        }),
      );
  }
}

const DONE = {
  approve: "approved",
  roles: "updated",
  reject: "rejected",
  suspend: "suspended",
  reactivate: "reactivated",
};

export function useAccountAction(onDone: () => void) {
  const client = useQueryClient();
  return useMutation({
    mutationFn: send,
    onSuccess: (_, action) => {
      toast.success(`${action.account.name} was ${DONE[action.kind]}.`);
      onDone();
    },
    onError: (error) => toast.error(errorMessage(error)),
    // Refresh even after a failure: someone else may have changed the account.
    onSettled: () => client.invalidateQueries({ queryKey: ["accounts"] }),
  });
}
