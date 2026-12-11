import "server-only";

import type {
  DestinationDetails,
  Paginated,
  Trip,
  TripDetail,
  TripStats,
  TripSummary,
  User,
} from "@/types/travelhub";

import { backend } from "./server";

export interface TripFilters {
  search?: string;
  status?: string;
  ordering?: string;
  page?: string;
  start_after?: string;
}

export interface TripPayload {
  title: string;
  description: string;
  start_date: string;
  end_date: string;
  status: string;
  budget: string | null;
  cover_image_url?: string;
}

export function getMe() {
  return backend<User>("/api/auth/me/");
}

export function listTrips(filters: TripFilters = {}) {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(filters)) {
    if (value) params.set(key, value);
  }
  const query = params.toString();
  return backend<Paginated<Trip>>(`/api/trips/${query ? `?${query}` : ""}`);
}

export function getTrip(id: string | number) {
  return backend<TripDetail>(`/api/trips/${id}/`);
}

export function getTripSummary(id: string | number) {
  return backend<TripSummary>(`/api/trips/${id}/summary/`);
}

export function getTripStats() {
  return backend<TripStats>("/api/trips/stats/");
}

export function createTrip(payload: TripPayload) {
  return backend<Trip>("/api/trips/", { method: "POST", body: payload });
}

export function updateTrip(id: string | number, payload: Partial<TripPayload>) {
  return backend<Trip>(`/api/trips/${id}/`, { method: "PATCH", body: payload });
}

export function deleteTrip(id: string | number) {
  return backend<void>(`/api/trips/${id}/`, { method: "DELETE" });
}

export function getDestinationDetails(id: string | number) {
  return backend<DestinationDetails>(`/api/destinations/${id}/details/`, { redirectOnUnauthorized: false });
}
