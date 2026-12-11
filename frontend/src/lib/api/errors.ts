import type { FieldErrors } from "@/types/travelhub";

export class ApiError extends Error {
  status: number;
  fieldErrors: FieldErrors;

  constructor(status: number, message: string, fieldErrors: FieldErrors = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.fieldErrors = fieldErrors;
  }
}

export function parseFieldErrors(data: unknown, prefix = ""): FieldErrors {
  const errors: FieldErrors = {};
  if (!data || typeof data !== "object" || Array.isArray(data)) return errors;

  for (const [key, value] of Object.entries(data as Record<string, unknown>)) {
    if (key === "detail" || key === "code") continue;
    const name = prefix ? `${prefix}.${key}` : key;
    if (typeof value === "string") {
      errors[name] = [value];
    } else if (Array.isArray(value) && value.every((item) => typeof item === "string")) {
      errors[name] = value as string[];
    } else if (value && typeof value === "object") {
      Object.assign(errors, parseFieldErrors(value, name));
    }
  }
  return errors;
}

export function messageForStatus(status: number, detail?: string) {
  switch (status) {
    case 0:
      return "Impossible de joindre le serveur TravelHub. Vérifiez votre connexion.";
    case 400:
      return detail ?? "Certaines informations sont invalides.";
    case 401:
      return "Votre session a expiré. Veuillez vous reconnecter.";
    case 403:
      return detail ?? "Vous n'avez pas la permission d'effectuer cette action.";
    case 404:
      return "La ressource demandée est introuvable.";
    case 429:
      return "Trop de requêtes. Réessayez dans un instant.";
    default:
      return status >= 500 ? "Le serveur TravelHub a rencontré une erreur." : detail ?? "Une erreur est survenue.";
  }
}

export function graphqlErrorStatus(message: string) {
  const text = message.toLowerCase();
  if (text.includes("authentification") || text.includes("jeton")) return 401;
  if (text.includes("introuvable")) return 404;
  if (text.includes("droit") || text.includes("propriétaire")) return 403;
  return 400;
}

export function errorMessage(error: unknown) {
  if (error instanceof ApiError) return error.message;
  return "Une erreur inattendue est survenue.";
}
