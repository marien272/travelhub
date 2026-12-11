"use server";

import { revalidatePath } from "next/cache";

import * as gql from "@/lib/api/graphql";
import { activitySchema, validateForm, type DateRange } from "@/lib/validation";
import type { FormState } from "@/types/travelhub";

import { errorToState, failure } from "./helpers";

function toInput(data: {
  name: string;
  description: string;
  category: gql.ActivityInput["category"];
  date: string;
  start_time: string;
  cost: string;
}): gql.ActivityInput {
  return {
    name: data.name,
    description: data.description,
    category: data.category,
    date: data.date,
    startTime: data.start_time || null,
    cost: data.cost === "" ? "0" : Number(data.cost).toFixed(2),
  };
}

function refresh(tripId: string, destinationId: string) {
  revalidatePath(`/trips/${tripId}`);
  revalidatePath(`/trips/${tripId}/destinations/${destinationId}`);
}

export async function createActivity(
  tripId: string,
  destinationId: string,
  dates: DateRange,
  formData: FormData,
): Promise<FormState> {
  const result = validateForm(activitySchema(dates), formData);
  if (!result.success) return failure("Veuillez corriger les champs indiqués.", result.fieldErrors);

  try {
    const { fieldErrors } = await gql.createActivity({ destinationId, ...toInput(result.data) });
    if (Object.keys(fieldErrors).length) return failure("Veuillez corriger les champs indiqués.", fieldErrors);
  } catch (error) {
    return errorToState(error);
  }
  refresh(tripId, destinationId);
  return { ok: true, message: "Activité ajoutée." };
}

export async function updateActivity(
  tripId: string,
  destinationId: string,
  activityId: string,
  dates: DateRange,
  formData: FormData,
): Promise<FormState> {
  const result = validateForm(activitySchema(dates), formData);
  if (!result.success) return failure("Veuillez corriger les champs indiqués.", result.fieldErrors);

  try {
    const { fieldErrors } = await gql.updateActivity(activityId, toInput(result.data));
    if (Object.keys(fieldErrors).length) return failure("Veuillez corriger les champs indiqués.", fieldErrors);
  } catch (error) {
    return errorToState(error);
  }
  refresh(tripId, destinationId);
  return { ok: true, message: "Activité modifiée." };
}

export async function deleteActivity(tripId: string, destinationId: string, activityId: string): Promise<FormState> {
  try {
    await gql.deleteActivity(activityId);
  } catch (error) {
    return errorToState(error);
  }
  refresh(tripId, destinationId);
  return { ok: true };
}
