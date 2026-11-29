import createClient from "openapi-fetch";
import type { components, paths } from "./schema";

export type Schemas = components["schemas"];

export interface ApiError {
  status: number;
  code: string;
  message: string;
}

/** Thrown by `unwrap`, so data-fetching libraries treat failures as errors. */
export class ApiFailure extends Error implements ApiError {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
  ) {
    super(message);
    this.name = "ApiFailure";
  }
}

export const createApiClient = (baseUrl = "") =>
  createClient<paths>({
    baseUrl,
    // Resolved per call, so tests can replace the global.
    fetch: (request) => globalThis.fetch(request),
  });

/** Browser client. Same origin in every app, so cookies travel automatically. */
export const api = createApiClient(globalThis.location?.origin ?? "");

interface Outcome<T> {
  data?: T;
  error?: unknown;
  response: Response;
}

export async function unwrap<T>(request: Promise<Outcome<T>>): Promise<T> {
  let outcome: Outcome<T>;
  try {
    outcome = await request;
  } catch {
    throw new ApiFailure(
      0,
      "NETWORK_ERROR",
      "The server could not be reached. Check your connection.",
    );
  }
  const { data, error, response } = outcome;
  if (!response.ok) {
    const body = (error as { error?: Partial<ApiError> } | undefined)?.error;
    throw new ApiFailure(
      response.status,
      body?.code ?? "UNKNOWN",
      body?.message ?? "Something went wrong. Please try again.",
    );
  }
  return data as T;
}

/** A message fit to show the user. */
export const errorMessage = (error: unknown) =>
  error instanceof ApiFailure
    ? error.message
    : "Something went wrong. Please try again.";
