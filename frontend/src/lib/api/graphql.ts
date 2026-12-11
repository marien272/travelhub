import "server-only";

import type { Activity, Destination, DestinationWithTrip, FieldErrors } from "@/types/travelhub";

import { mutationErrors } from "./client";
import { backendGraphQL } from "./server";

const ACTIVITY_FIELDS = `
  id name description category categoryLabel date startTime cost
`;

const DESTINATION_FIELDS = `
  id city country countryCode arrivalDate departureDate notes imageUrl activitiesCount totalCost
  activities { ${ACTIVITY_FIELDS} }
`;

export const TRIP_DESTINATIONS_QUERY = `
  query TripDestinations($tripId: ID) {
    destinations(tripId: $tripId, limit: 100) { ${DESTINATION_FIELDS} }
  }
`;

export const DESTINATION_QUERY = `
  query Destination($id: ID!) {
    destination(id: $id) {
      ${DESTINATION_FIELDS}
      trip { id title startDate endDate myRole }
    }
  }
`;

const ERRORS = "errors { field messages }";

export const CREATE_DESTINATION = `
  mutation CreateDestination($input: DestinationInput!) {
    createDestination(input: $input) { destination { id } ${ERRORS} }
  }
`;

export const UPDATE_DESTINATION = `
  mutation UpdateDestination($id: ID!, $input: DestinationInput!) {
    updateDestination(id: $id, input: $input) { destination { id imageUrl } ${ERRORS} }
  }
`;

export const DELETE_DESTINATION = `
  mutation DeleteDestination($id: ID!) { deleteDestination(id: $id) { ok } }
`;

export const CREATE_ACTIVITY = `
  mutation CreateActivity($input: ActivityMutationInput!) {
    createActivity(input: $input) { activity { id } ${ERRORS} }
  }
`;

export const UPDATE_ACTIVITY = `
  mutation UpdateActivity($id: ID!, $input: ActivityMutationInput!) {
    updateActivity(id: $id, input: $input) { activity { id } ${ERRORS} }
  }
`;

export const DELETE_ACTIVITY = `
  mutation DeleteActivity($id: ID!) { deleteActivity(id: $id) { ok } }
`;

type MutationError = { field: string; messages: string[] }[];

export interface MutationResult {
  id?: string;
  fieldErrors: FieldErrors;
}

export async function getTripDestinations(tripId: string) {
  const data = await backendGraphQL<{ destinations: Destination[] }>(TRIP_DESTINATIONS_QUERY, { tripId });
  return data.destinations;
}

export async function getDestination(id: string) {
  const data = await backendGraphQL<{ destination: DestinationWithTrip }>(DESTINATION_QUERY, { id });
  return data.destination;
}

export interface DestinationInput {
  tripId?: string;
  city?: string;
  country?: string;
  arrivalDate?: string;
  departureDate?: string;
  notes?: string;
  imageUrl?: string;
}

export async function createDestination(input: DestinationInput): Promise<MutationResult> {
  const data = await backendGraphQL<{
    createDestination: { destination: { id: string } | null; errors: MutationError };
  }>(CREATE_DESTINATION, { input });
  const result = data.createDestination;
  return { id: result.destination?.id, fieldErrors: mutationErrors(result.errors) };
}

export async function updateDestination(id: string, input: DestinationInput): Promise<MutationResult> {
  const data = await backendGraphQL<{
    updateDestination: { destination: { id: string } | null; errors: MutationError };
  }>(UPDATE_DESTINATION, { id, input });
  const result = data.updateDestination;
  return { id: result.destination?.id, fieldErrors: mutationErrors(result.errors) };
}

export async function deleteDestination(id: string) {
  await backendGraphQL<{ deleteDestination: { ok: boolean } }>(DELETE_DESTINATION, { id });
}

export interface ActivityInput {
  destinationId?: string;
  name?: string;
  description?: string;
  category?: Activity["category"];
  date?: string;
  startTime?: string | null;
  cost?: string;
}

export async function createActivity(input: ActivityInput): Promise<MutationResult> {
  const data = await backendGraphQL<{
    createActivity: { activity: { id: string } | null; errors: MutationError };
  }>(CREATE_ACTIVITY, { input });
  const result = data.createActivity;
  return { id: result.activity?.id, fieldErrors: mutationErrors(result.errors) };
}

export async function updateActivity(id: string, input: ActivityInput): Promise<MutationResult> {
  const data = await backendGraphQL<{
    updateActivity: { activity: { id: string } | null; errors: MutationError };
  }>(UPDATE_ACTIVITY, { id, input });
  const result = data.updateActivity;
  return { id: result.activity?.id, fieldErrors: mutationErrors(result.errors) };
}

export async function deleteActivity(id: string) {
  await backendGraphQL<{ deleteActivity: { ok: boolean } }>(DELETE_ACTIVITY, { id });
}
