import type { FieldErrors } from "@/types/travelhub";

import { ApiError, graphqlErrorStatus, messageForStatus, parseFieldErrors } from "./errors";

type Method = "GET" | "POST" | "PUT" | "PATCH" | "DELETE";

export interface RequestOptions {
  method?: Method;
  body?: unknown;
  token?: string;
  cache?: RequestCache;
  revalidate?: number;
}

export async function apiRequest<T>(baseUrl: string, path: string, options: RequestOptions = {}): Promise<T> {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (options.body !== undefined) headers["Content-Type"] = "application/json";
  if (options.token) headers.Authorization = `Bearer ${options.token}`;

  let response: Response;
  try {
    response = await fetch(`${baseUrl}${path}`, {
      method: options.method ?? "GET",
      headers,
      body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
      cache: options.revalidate === undefined ? (options.cache ?? "no-store") : undefined,
      next: options.revalidate === undefined ? undefined : { revalidate: options.revalidate },
    });
  } catch {
    throw new ApiError(0, messageForStatus(0));
  }

  if (response.status === 204 || response.status === 205) {
    return undefined as T;
  }

  const data: unknown = await response.json().catch(() => null);

  if (!response.ok) {
    const detail =
      data && typeof data === "object" && "detail" in data ? String((data as { detail: unknown }).detail) : undefined;
    throw new ApiError(response.status, messageForStatus(response.status, detail), parseFieldErrors(data));
  }
  return data as T;
}

interface GraphQLResponse<T> {
  data?: T | null;
  errors?: { message: string }[];
}

export async function graphqlRequest<T>(
  baseUrl: string,
  query: string,
  variables: Record<string, unknown> = {},
  token?: string,
): Promise<T> {
  const headers: Record<string, string> = { "Content-Type": "application/json", Accept: "application/json" };
  if (token) headers.Authorization = `Bearer ${token}`;

  let response: Response;
  try {
    response = await fetch(`${baseUrl}/graphql/`, {
      method: "POST",
      headers,
      body: JSON.stringify({ query, variables }),
      cache: "no-store",
    });
  } catch {
    throw new ApiError(0, messageForStatus(0));
  }

  const payload = (await response.json().catch(() => null)) as GraphQLResponse<T> | null;

  if (response.status === 401) {
    throw new ApiError(401, messageForStatus(401));
  }
  if (payload?.errors?.length) {
    const message = payload.errors[0].message;
    const status = graphqlErrorStatus(message);
    throw new ApiError(status, status === 401 ? messageForStatus(401) : message);
  }
  if (!response.ok || !payload?.data) {
    throw new ApiError(response.status || 500, messageForStatus(response.status || 500));
  }
  return payload.data;
}

export function mutationErrors(errors: { field: string; messages: string[] }[] | null | undefined): FieldErrors {
  const result: FieldErrors = {};
  for (const error of errors ?? []) {
    result[error.field] = error.messages;
  }
  return result;
}
