import "server-only";

import { redirect } from "next/navigation";

import { getAccessToken } from "@/lib/auth/session";
import { API_URL } from "@/lib/config";

import { apiRequest, graphqlRequest, type RequestOptions } from "./client";
import { ApiError } from "./errors";

interface ServerOptions {
  redirectOnUnauthorized?: boolean;
}

async function withAuthRedirect<T>(request: () => Promise<T>, options: ServerOptions): Promise<T> {
  try {
    return await request();
  } catch (error) {
    if (error instanceof ApiError && error.status === 401 && options.redirectOnUnauthorized !== false) {
      redirect("/login?reason=expired");
    }
    throw error;
  }
}

export async function backend<T>(path: string, options: RequestOptions & ServerOptions = {}) {
  const token = await getAccessToken();
  return withAuthRedirect(() => apiRequest<T>(API_URL, path, { ...options, token }), options);
}

export async function backendGraphQL<T>(
  query: string,
  variables: Record<string, unknown> = {},
  options: ServerOptions = {},
) {
  const token = await getAccessToken();
  return withAuthRedirect(() => graphqlRequest<T>(API_URL, query, variables, token), options);
}
