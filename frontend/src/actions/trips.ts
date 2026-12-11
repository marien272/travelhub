"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";

import * as rest from "@/lib/api/rest";
import { tripSchema, validateForm } from "@/lib/validation";
import type { FormState } from "@/types/travelhub";

import { errorToState, failure } from "./helpers";

function toPayload(data: { budget: string } & Omit<rest.TripPayload, "budget">): rest.TripPayload {
  return { ...data, budget: data.budget === "" ? null : Number(data.budget).toFixed(2) };
}

export async function createTrip(formData: FormData): Promise<FormState> {
  const result = validateForm(tripSchema, formData);
  if (!result.success) return failure("Veuillez corriger les champs indiqués.", result.fieldErrors);

  let tripId: number;
  try {
    const trip = await rest.createTrip(toPayload(result.data));
    tripId = trip.id;
  } catch (error) {
    return errorToState(error);
  }
  revalidatePath("/trips");
  revalidatePath("/dashboard");
  redirect(`/trips/${tripId}`);
}

export async function updateTrip(tripId: string, formData: FormData): Promise<FormState> {
  const result = validateForm(tripSchema, formData);
  if (!result.success) return failure("Veuillez corriger les champs indiqués.", result.fieldErrors);

  try {
    await rest.updateTrip(tripId, toPayload(result.data));
  } catch (error) {
    return errorToState(error);
  }
  revalidatePath("/trips");
  revalidatePath(`/trips/${tripId}`);
  redirect(`/trips/${tripId}`);
}

export async function deleteTrip(tripId: string): Promise<FormState> {
  try {
    await rest.deleteTrip(tripId);
  } catch (error) {
    return errorToState(error);
  }
  revalidatePath("/trips");
  revalidatePath("/dashboard");
  redirect("/trips?deleted=1");
}
