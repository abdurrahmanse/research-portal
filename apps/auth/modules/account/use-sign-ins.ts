"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { api, unwrap } from "@repo/api-client";
import { errorMessage } from "@/lib/error-message";

export function useSignIns() {
  const client = useQueryClient();
  const refresh = () => client.invalidateQueries({ queryKey: ["sign-ins"] });
  const sessions = useQuery({
    queryKey: ["sign-ins", "sessions"],
    queryFn: () => unwrap(api.GET("/api/v1/auth/me/sessions")),
  });
  const devices = useQuery({
    queryKey: ["sign-ins", "devices"],
    queryFn: () => unwrap(api.GET("/api/v1/auth/me/devices")),
  });
  const options = (done: string) => ({
    onSuccess: () => toast.success(done),
    onError: (error: unknown) => toast.error(errorMessage(error)),
    onSettled: refresh,
  });
  const endSession = useMutation({
    mutationFn: (id: string) =>
      unwrap(
        api.DELETE("/api/v1/auth/me/sessions/{session_id}", {
          params: { path: { session_id: id } },
        }),
      ),
    ...options("That session was signed out."),
  });
  const forgetDevice = useMutation({
    mutationFn: (id: string) =>
      unwrap(
        api.DELETE("/api/v1/auth/me/devices/{device_id}", {
          params: { path: { device_id: id } },
        }),
      ),
    ...options("That device will be asked for a code again."),
  });
  return { sessions, devices, endSession, forgetDevice, refresh };
}
