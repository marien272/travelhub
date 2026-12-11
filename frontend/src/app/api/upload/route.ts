import { randomUUID } from "node:crypto";

import { revalidatePath } from "next/cache";
import { NextResponse } from "next/server";

import { apiRequest, graphqlRequest } from "@/lib/api/client";
import { ApiError } from "@/lib/api/errors";
import { DESTINATION_QUERY, UPDATE_DESTINATION } from "@/lib/api/graphql";
import { getAccessToken } from "@/lib/auth/session";
import { API_URL } from "@/lib/config";
import { IMAGE_BUCKET, IMAGE_TYPES, MAX_IMAGE_SIZE, getSupabaseAdmin } from "@/lib/supabase";
import type { DestinationWithTrip, Role, TripDetail } from "@/types/travelhub";

function fail(message: string, status: number) {
  return NextResponse.json({ message }, { status });
}

async function findRole(target: string, id: string, token: string): Promise<{ role: Role | null; tripId: string }> {
  if (target === "trip") {
    const trip = await apiRequest<TripDetail>(API_URL, `/api/trips/${id}/`, { token });
    return { role: trip.my_role, tripId: String(trip.id) };
  }
  const data = await graphqlRequest<{ destination: DestinationWithTrip }>(API_URL, DESTINATION_QUERY, { id }, token);
  return { role: data.destination.trip.myRole, tripId: data.destination.trip.id };
}

async function saveUrl(target: string, id: string, url: string, token: string) {
  if (target === "trip") {
    await apiRequest(API_URL, `/api/trips/${id}/`, { method: "PATCH", body: { cover_image_url: url }, token });
    return;
  }
  const data = await graphqlRequest<{ updateDestination: { errors: { field: string; messages: string[] }[] } }>(
    API_URL,
    UPDATE_DESTINATION,
    { id, input: { imageUrl: url } },
    token,
  );
  if (data.updateDestination.errors?.length) {
    throw new ApiError(400, data.updateDestination.errors[0].messages[0]);
  }
}

export async function POST(request: Request) {
  const token = await getAccessToken();
  if (!token) return fail("Vous devez être connecté.", 401);

  const formData = await request.formData().catch(() => null);
  const file = formData?.get("file");
  const target = String(formData?.get("target") ?? "");
  const id = String(formData?.get("id") ?? "");

  if (!(file instanceof File) || file.size === 0) return fail("Aucune image reçue.", 400);
  if (!["trip", "destination"].includes(target) || !/^\d+$/.test(id)) return fail("Cible invalide.", 400);
  const extension = IMAGE_TYPES[file.type];
  if (!extension) return fail("Format accepté : JPEG, PNG ou WebP.", 400);
  if (file.size > MAX_IMAGE_SIZE) return fail("L'image ne doit pas dépasser 5 Mo.", 413);

  let tripId: string;
  try {
    const { role, tripId: foundTripId } = await findRole(target, id, token);
    if (role !== "owner" && role !== "editor") return fail("Vous ne pouvez pas modifier ce voyage.", 403);
    tripId = foundTripId;
  } catch (error) {
    if (error instanceof ApiError) return fail(error.message, error.status || 502);
    throw error;
  }

  let supabase;
  try {
    supabase = getSupabaseAdmin();
  } catch (error) {
    return fail((error as Error).message, 500);
  }

  const path = `${target}s/${id}/${randomUUID()}.${extension}`;
  const upload = await supabase.storage
    .from(IMAGE_BUCKET)
    .upload(path, await file.arrayBuffer(), { contentType: file.type, upsert: false });
  if (upload.error) return fail(`Supabase Storage : ${upload.error.message}`, 502);

  const { data } = supabase.storage.from(IMAGE_BUCKET).getPublicUrl(path);

  try {
    await saveUrl(target, id, data.publicUrl, token);
  } catch (error) {
    await supabase.storage.from(IMAGE_BUCKET).remove([path]);
    return fail(error instanceof ApiError ? error.message : "Impossible d'enregistrer l'image.", 502);
  }

  revalidatePath(`/trips/${tripId}`, "layout");
  revalidatePath("/trips");
  return NextResponse.json({ url: data.publicUrl }, { status: 201 });
}
