import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { Suspense } from "react";
import { CalendarDays, ChevronLeft, Luggage, MapPin, Pencil, Plus, Trash2, Users } from "lucide-react";

import { createDestination } from "@/actions/destinations";
import { deleteTrip } from "@/actions/trips";
import { ConfirmButton } from "@/components/common/confirm-button";
import { EmptyState } from "@/components/common/empty-state";
import { DestinationCard } from "@/components/destinations/destination-card";
import { DestinationFormDialog } from "@/components/destinations/destination-form-dialog";
import { ImageUploader } from "@/components/images/image-uploader";
import { TripStatusBadge } from "@/components/trips/trip-status-badge";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { getTripDestinations } from "@/lib/api/graphql";
import { loadOrNotFound } from "@/lib/api/load";
import { getTrip, getTripSummary } from "@/lib/api/rest";
import { formatDateRange, formatMoney } from "@/lib/utils";
import type { DateRange } from "@/lib/validation";

type Params = { params: Promise<{ tripId: string }> };

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const { tripId } = await params;
  return { title: `Voyage #${tripId}` };
}

async function DestinationsSection({ tripId, dates, canEdit }: { tripId: string; dates: DateRange; canEdit: boolean }) {
  const destinations = await getTripDestinations(tripId);
  const addButton = canEdit ? (
    <DestinationFormDialog
      title="Nouvelle destination"
      tripDates={dates}
      action={createDestination.bind(null, tripId, dates)}
      trigger={
        <Button size="sm">
          <Plus /> Ajouter une destination
        </Button>
      }
    />
  ) : null;

  return (
    <section className="space-y-4" aria-labelledby="destinations-title">
      <div className="flex items-center justify-between gap-2">
        <h2 id="destinations-title" className="text-xl font-semibold">
          Destinations
        </h2>
        {destinations.length ? addButton : null}
      </div>
      {destinations.length === 0 ? (
        <EmptyState
          icon={<MapPin className="size-10" />}
          title="Aucune destination"
          description={canEdit ? "Ajoutez la première étape de votre voyage." : "Ce voyage ne contient encore aucune destination."}
          action={addButton}
        />
      ) : (
        <ol className="space-y-3">
          {destinations.map((destination, index) => (
            <DestinationCard key={destination.id} tripId={tripId} destination={destination} index={index} />
          ))}
        </ol>
      )}
    </section>
  );
}

async function SummaryCard({ tripId }: { tripId: string }) {
  const summary = await getTripSummary(tripId);
  return (
    <Card>
      <CardHeader>
        <CardTitle>Budget</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3 text-sm">
        <div className="flex justify-between">
          <span className="text-muted-foreground">Budget prévu</span>
          <span className="font-medium">{formatMoney(summary.budget)}</span>
        </div>
        <div className="flex justify-between">
          <span className="text-muted-foreground">Coût des activités</span>
          <span className="font-medium">{formatMoney(summary.total_cost)}</span>
        </div>
        {summary.remaining_budget !== null ? (
          <div className="flex justify-between">
            <span className="text-muted-foreground">Reste</span>
            <span className={summary.over_budget ? "font-semibold text-destructive" : "font-semibold text-success"}>
              {formatMoney(summary.remaining_budget)}
            </span>
          </div>
        ) : null}
        {summary.by_category.length ? (
          <ul className="space-y-1 border-t pt-3">
            {summary.by_category.map((row) => (
              <li key={row.category} className="flex justify-between">
                <span>
                  {row.label} <span className="text-muted-foreground">({row.count})</span>
                </span>
                <span>{formatMoney(row.cost)}</span>
              </li>
            ))}
          </ul>
        ) : null}
      </CardContent>
    </Card>
  );
}

export default async function TripPage({ params }: Params) {
  const { tripId } = await params;
  const trip = await loadOrNotFound(getTrip(tripId));
  const canEdit = trip.my_role === "owner" || trip.my_role === "editor";
  const isOwner = trip.my_role === "owner";
  const dates = { start: trip.start_date, end: trip.end_date };

  return (
    <div className="space-y-8">
      <Link href="/trips" className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground">
        <ChevronLeft className="size-4" /> Mes voyages
      </Link>

      <div className="overflow-hidden rounded-2xl border bg-card">
        <div className="relative h-48 bg-gradient-to-br from-sky-100 to-indigo-100 sm:h-64">
          {trip.cover_image_url ? (
            <Image src={trip.cover_image_url} alt={`Image du voyage ${trip.title}`} fill priority sizes="100vw" className="object-cover" />
          ) : (
            <div className="flex h-full items-center justify-center text-sky-700/40">
              <Luggage className="size-14" aria-hidden />
            </div>
          )}
        </div>
        <div className="flex flex-col gap-4 p-5 md:flex-row md:items-start md:justify-between">
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-2">
              <h1 className="text-2xl font-bold sm:text-3xl">{trip.title}</h1>
              <TripStatusBadge status={trip.status} label={trip.status_label} />
            </div>
            <p className="flex items-center gap-1.5 text-muted-foreground">
              <CalendarDays className="size-4" /> {formatDateRange(trip.start_date, trip.end_date)} · {trip.duration_days} jours
            </p>
            {trip.description ? <p className="max-w-2xl">{trip.description}</p> : null}
          </div>
          <div className="flex flex-wrap items-start gap-2">
            {canEdit ? <ImageUploader target="trip" id={String(trip.id)} label="Image de couverture" /> : null}
            {canEdit ? (
              <Button asChild variant="outline" size="sm">
                <Link href={`/trips/${trip.id}/edit`}>
                  <Pencil /> Modifier
                </Link>
              </Button>
            ) : null}
            {isOwner ? (
              <ConfirmButton
                action={deleteTrip.bind(null, String(trip.id))}
                confirmMessage={`Supprimer définitivement le voyage « ${trip.title} » et toutes ses destinations ?`}
              >
                <Trash2 /> Supprimer
              </ConfirmButton>
            ) : null}
          </div>
        </div>
      </div>

      <div className="grid gap-8 lg:grid-cols-[1fr_320px]">
        <Suspense fallback={<Skeleton className="h-64" />}>
          <DestinationsSection tripId={String(trip.id)} dates={dates} canEdit={canEdit} />
        </Suspense>

        <aside className="space-y-4">
          <Suspense fallback={<Skeleton className="h-48" />}>
            <SummaryCard tripId={String(trip.id)} />
          </Suspense>
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Users className="size-4" /> Participants
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ul className="space-y-2 text-sm">
                {trip.participations.map((participation) => (
                  <li key={participation.id} className="flex items-center justify-between gap-2">
                    <span>{participation.user.first_name || participation.user.username}</span>
                    <Badge variant={participation.role === "owner" ? "default" : "secondary"}>{participation.role_label}</Badge>
                  </li>
                ))}
              </ul>
            </CardContent>
          </Card>
        </aside>
      </div>
    </div>
  );
}
