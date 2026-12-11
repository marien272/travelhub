import "server-only";

import { isRedirectError } from "next/dist/client/components/redirect-error";

import { ApiError } from "@/lib/api/errors";
import type { FieldErrors, FormState } from "@/types/travelhub";

export function failure(message: string, fieldErrors?: FieldErrors): FormState {
  return { ok: false, message, fieldErrors };
}

export function errorToState(error: unknown): FormState {
  if (isRedirectError(error)) throw error;
  if (error instanceof ApiError) {
    const hasFields = Object.keys(error.fieldErrors).length > 0;
    return failure(hasFields && error.status === 400 ? "Veuillez corriger les champs indiqués." : error.message, error.fieldErrors);
  }
  console.error(error);
  return failure("Une erreur inattendue est survenue.");
}
