"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";

import * as gql from "@/lib/api/graphql";
import { destinationSchema, validateForm, type DateRange } from "@/lib/validation";
import type { FormState } from "@/types/travelhub";

import { errorToState, failure } from "./helpers";

function toInput(data: { city: string; country: string; arrival_date: string; departure_date: string; notes: string }) {
  return {
    city: data.city,
    country: data.country,
    arrivalDate: data.arrival_date,
    departureDate: data.departure_date,
    notes: data.notes,
  };
}

export async function createDestination(tripId: string, tripDates: DateRange, formData: FormData): Promise<FormState> {
  const result = validateForm(destinationSchema(tripDates), formData);
  if (!result.success) return failure("Veuillez corriger les champs indiqués.", result.fieldErrors);

  try {
    const { fieldErrors } = await gql.createDestination({ tripId, ...toInput(result.data) });
    if (Object.keys(fieldErrors).length) return failure("Veuillez corriger les champs indiqués.", fieldErrors);
  } catch (error) {
    return errorToState(error);
  }
  revalidatePath(`/trips/${tripId}`);
  return { ok: true, message: "Destination ajoutée." };
}

export async function updateDestination(
  tripId: string,
  destinationId: string,
  tripDates: DateRange,
  formData: FormData,
): Promise<FormState> {
  const result = validateForm(destinationSchema(tripDates), formData);
  if (!result.success) return failure("Veuillez corriger les champs indiqués.", result.fieldErrors);

  try {
    const { fieldErrors } = await gql.updateDestination(destinationId, toInput(result.data));
    if (Object.keys(fieldErrors).length) return failure("Veuillez corriger les champs indiqués.", fieldErrors);
  } catch (error) {
    return errorToState(error);
  }
  revalidatePath(`/trips/${tripId}`);
  revalidatePath(`/trips/${tripId}/destinations/${destinationId}`);
  return { ok: true, message: "Destination modifiée." };
}

export async function deleteDestination(tripId: string, destinationId: string): Promise<FormState> {
  try {
    await gql.deleteDestination(destinationId);
  } catch (error) {
    return errorToState(error);
  }
  revalidatePath(`/trips/${tripId}`);
  redirect(`/trips/${tripId}`);
}
