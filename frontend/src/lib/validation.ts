import { z } from "zod";

import type { FieldErrors } from "@/types/travelhub";

const DATE_PATTERN = /^\d{4}-\d{2}-\d{2}$/;
const TIME_PATTERN = /^\d{2}:\d{2}(:\d{2})?$/;

const requiredDate = (label: string) =>
  z.string().trim().min(1, `${label} est obligatoire.`).regex(DATE_PATTERN, `${label} est invalide.`);

const positiveAmount = (message: string) =>
  z
    .string()
    .trim()
    .refine((value) => value === "" || (!Number.isNaN(Number(value)) && Number(value) >= 0), message);

export interface DateRange {
  start: string;
  end: string;
}

export const loginSchema = z.object({
  username: z.string().trim().min(1, "Le nom d'utilisateur est obligatoire."),
  password: z.string().min(1, "Le mot de passe est obligatoire."),
});

export const registerSchema = z
  .object({
    username: z.string().trim().min(3, "Au moins 3 caractères.").max(150, "150 caractères maximum."),
    email: z.email("Courriel invalide."),
    first_name: z.string().trim().max(150),
    last_name: z.string().trim().max(150),
    password: z.string().min(8, "Le mot de passe doit contenir au moins 8 caractères."),
    password_confirm: z.string(),
  })
  .refine((data) => data.password === data.password_confirm, {
    path: ["password_confirm"],
    error: "Les mots de passe ne correspondent pas.",
  });

export const tripSchema = z
  .object({
    title: z.string().trim().min(1, "Le titre est obligatoire.").max(150, "150 caractères maximum."),
    description: z.string().trim().max(2000, "2000 caractères maximum."),
    start_date: requiredDate("La date de début"),
    end_date: requiredDate("La date de fin"),
    status: z.enum(["draft", "planned", "ongoing", "completed", "cancelled"], { error: "Statut invalide." }),
    budget: positiveAmount("Le budget doit être un nombre positif."),
  })
  .refine((data) => data.end_date >= data.start_date, {
    path: ["end_date"],
    error: "La date de fin doit être postérieure ou égale à la date de début.",
  });

export function destinationSchema(trip?: DateRange) {
  return z
    .object({
      city: z.string().trim().min(1, "La ville est obligatoire.").max(120),
      country: z.string().trim().min(1, "Le pays est obligatoire.").max(120),
      arrival_date: requiredDate("La date d'arrivée"),
      departure_date: requiredDate("La date de départ"),
      notes: z.string().trim().max(2000),
    })
    .superRefine((data, ctx) => {
      if (data.departure_date < data.arrival_date) {
        ctx.addIssue({ code: "custom", path: ["departure_date"], message: "Le départ doit suivre l'arrivée." });
      }
      if (trip && data.arrival_date < trip.start) {
        ctx.addIssue({ code: "custom", path: ["arrival_date"], message: "L'arrivée précède le début du voyage." });
      }
      if (trip && data.departure_date > trip.end) {
        ctx.addIssue({ code: "custom", path: ["departure_date"], message: "Le départ dépasse la fin du voyage." });
      }
    });
}

export function activitySchema(destination?: DateRange) {
  return z
    .object({
      name: z.string().trim().min(1, "Le nom est obligatoire.").max(150),
      description: z.string().trim().max(2000),
      category: z.enum(
        ["culture", "nature", "gastronomy", "sport", "shopping", "nightlife", "transport", "other"],
        { error: "Catégorie invalide." },
      ),
      date: requiredDate("La date"),
      start_time: z
        .string()
        .trim()
        .refine((value) => value === "" || TIME_PATTERN.test(value), "Heure invalide."),
      cost: positiveAmount("Le coût doit être un nombre positif."),
    })
    .superRefine((data, ctx) => {
      if (destination && (data.date < destination.start || data.date > destination.end)) {
        ctx.addIssue({
          code: "custom",
          path: ["date"],
          message: "La date doit être comprise dans les dates de la destination.",
        });
      }
    });
}

export type ValidationResult<T> = { success: true; data: T } | { success: false; fieldErrors: FieldErrors };

export function validateForm<T>(schema: z.ZodType<T>, formData: FormData): ValidationResult<T> {
  const values: Record<string, string> = {};
  formData.forEach((value, key) => {
    if (typeof value === "string") values[key] = value;
  });
  const result = schema.safeParse(values);
  if (result.success) return { success: true, data: result.data };

  const fieldErrors: FieldErrors = {};
  for (const issue of result.error.issues) {
    const key = String(issue.path[0] ?? "form");
    fieldErrors[key] = [...(fieldErrors[key] ?? []), issue.message];
  }
  return { success: false, fieldErrors };
}
