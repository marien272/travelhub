import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import { CalendarDays, ChevronLeft, MapPin, Pencil, Trash2 } from "lucide-react";

import { deleteDestination, updateDestination } from "@/actions/destinations";
import { ActivityList } from "@/components/activities/activity-list";
import { ConfirmButton } from "@/components/common/confirm-button";
import { DestinationFormDialog } from "@/components/destinations/destination-form-dialog";
import { WeatherPanel } from "@/components/destinations/weather-panel";
import { ImageUploader } from "@/components/images/image-uploader";
import { Button } from "@/components/ui/button";
import { getDestination } from "@/lib/api/graphql";
import { loadOrNotFound } from "@/lib/api/load";
import { formatDateRange, formatMoney } from "@/lib/utils";

type Params = { params: Promise<{ tripId: string; destinationId: string }> };

export const metadata: Metadata = { title: "Destination" };

export default async function DestinationPage({ params }: Params) {
  const { tripId, destinationId } = await params;
  const destination = await loadOrNotFound(getDestination(destinationId));
  if (destination.trip.id !== tripId) notFound();

  const canEdit = destination.trip.myRole === "owner" || destination.trip.myRole === "editor";
  const tripDates = { start: destination.trip.startDate, end: destination.trip.endDate };
  const stayDates = { start: destination.arrivalDate, end: destination.departureDate };

  return (
    <div className="space-y-8">
      <Link
        href={`/trips/${tripId}`}
        className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground"
      >
        <ChevronLeft className="size-4" /> {destination.trip.title}
      </Link>

      <div className="grid gap-6 md:grid-cols-[280px_1fr]">
        <div className="relative aspect-[4/3] overflow-hidden rounded-2xl border bg-gradient-to-br from-sky-100 to-emerald-100">
          {destination.imageUrl ? (
            <Image src={destination.imageUrl} alt={`Photo de ${destination.city}`} fill sizes="280px" className="object-cover" />
          ) : (
            <div className="flex h-full items-center justify-center text-sky-700/40">
              <MapPin className="size-12" aria-hidden />
            </div>
          )}
        </div>
        <div className="flex flex-col gap-3">
          <h1 className="text-2xl font-bold sm:text-3xl">
            {destination.city}, {destination.country}
          </h1>
          <p className="flex items-center gap-1.5 text-muted-foreground">
            <CalendarDays className="size-4" /> {formatDateRange(destination.arrivalDate, destination.departureDate)}
          </p>
          <p className="text-sm text-muted-foreground">
            {destination.activitiesCount} activité{destination.activitiesCount > 1 ? "s" : ""} ·{" "}
            {formatMoney(destination.totalCost)}
          </p>
          {destination.notes ? <p>{destination.notes}</p> : null}
          {canEdit ? (
            <div className="flex flex-wrap items-start gap-2 pt-2">
              <ImageUploader target="destination" id={destination.id} label="Ajouter une photo" />
              <DestinationFormDialog
                title="Modifier la destination"
                tripDates={tripDates}
                destination={destination}
                action={updateDestination.bind(null, tripId, destination.id, tripDates)}
                trigger={
                  <Button variant="outline" size="sm">
                    <Pencil /> Modifier
                  </Button>
                }
              />
              <ConfirmButton
                action={deleteDestination.bind(null, tripId, destination.id)}
                confirmMessage={`Supprimer ${destination.city} et ses activités ?`}
              >
                <Trash2 /> Supprimer
              </ConfirmButton>
            </div>
          ) : null}
        </div>
      </div>

      <section className="space-y-4" aria-labelledby="enriched-title">
        <h2 id="enriched-title" className="text-xl font-semibold">
          Informations enrichies
        </h2>
        <WeatherPanel destinationId={destination.id} />
      </section>

      <ActivityList
        tripId={tripId}
        destinationId={destination.id}
        dates={stayDates}
        activities={destination.activities}
        canEdit={canEdit}
      />
    </div>
  );
}
