import type { Metadata } from "next";
import Link from "next/link";

import { updateTrip } from "@/actions/trips";
import { ErrorPanel } from "@/components/common/error-panel";
import { PageHeader } from "@/components/common/page-header";
import { TripForm } from "@/components/trips/trip-form";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { loadOrNotFound } from "@/lib/api/load";
import { getTrip } from "@/lib/api/rest";

export const metadata: Metadata = { title: "Modifier le voyage" };

export default async function EditTripPage({ params }: { params: Promise<{ tripId: string }> }) {
  const { tripId } = await params;
  const trip = await loadOrNotFound(getTrip(tripId));

  if (trip.my_role !== "owner" && trip.my_role !== "editor") {
    return (
      <ErrorPanel
        title="Accès refusé"
        message="Vous êtes lecteur de ce voyage : seuls le propriétaire et les éditeurs peuvent le modifier."
        action={
          <Button asChild variant="outline">
            <Link href={`/trips/${trip.id}`}>Retour au voyage</Link>
          </Button>
        }
      />
    );
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <PageHeader title="Modifier le voyage" description={trip.title} />
      <Card>
        <CardContent>
          <TripForm
            action={updateTrip.bind(null, tripId)}
            trip={trip}
            submitLabel="Enregistrer les modifications"
            cancelHref={`/trips/${trip.id}`}
          />
        </CardContent>
      </Card>
    </div>
  );
}
