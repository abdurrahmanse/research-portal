import { ApiFailure } from "@repo/api-client";

export const errorMessage = (error: unknown) =>
  error instanceof ApiFailure
    ? error.message
    : "Something went wrong. Please try again.";
