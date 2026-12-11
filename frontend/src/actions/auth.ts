"use server";

import { redirect } from "next/navigation";

import { apiRequest } from "@/lib/api/client";
import { ApiError } from "@/lib/api/errors";
import { clearSession, getAccessToken, getRefreshToken, setSession } from "@/lib/auth/session";
import { API_URL } from "@/lib/config";
import { loginSchema, registerSchema, validateForm } from "@/lib/validation";
import type { FormState } from "@/types/travelhub";

import { errorToState, failure } from "./helpers";

interface Tokens {
  access: string;
  refresh: string;
}

function safeNext(value: FormDataEntryValue | null) {
  const next = typeof value === "string" ? value : "";
  return next.startsWith("/") && !next.startsWith("//") ? next : "/dashboard";
}

export async function login(formData: FormData): Promise<FormState> {
  const result = validateForm(loginSchema, formData);
  if (!result.success) return failure("Veuillez remplir tous les champs.", result.fieldErrors);

  try {
    const tokens = await apiRequest<Tokens>(API_URL, "/api/auth/token/", { method: "POST", body: result.data });
    await setSession(tokens.access, tokens.refresh);
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) {
      return failure("Nom d'utilisateur ou mot de passe incorrect.");
    }
    return errorToState(error);
  }
  redirect(safeNext(formData.get("next")));
}

export async function register(formData: FormData): Promise<FormState> {
  const result = validateForm(registerSchema, formData);
  if (!result.success) return failure("Veuillez corriger les champs indiqués.", result.fieldErrors);

  try {
    await apiRequest(API_URL, "/api/auth/register/", { method: "POST", body: result.data });
    const tokens = await apiRequest<Tokens>(API_URL, "/api/auth/token/", {
      method: "POST",
      body: { username: result.data.username, password: result.data.password },
    });
    await setSession(tokens.access, tokens.refresh);
  } catch (error) {
    return errorToState(error);
  }
  redirect("/dashboard");
}

export async function logout() {
  const refresh = await getRefreshToken();
  const access = await getAccessToken();
  if (refresh && access) {
    await apiRequest(API_URL, "/api/auth/logout/", { method: "POST", body: { refresh }, token: access }).catch(
      () => undefined,
    );
  }
  await clearSession();
  redirect("/login?reason=logout");
}
