import type { Metadata } from "next";

import { createTrip } from "@/actions/trips";
import { PageHeader } from "@/components/common/page-header";
import { TripForm } from "@/components/trips/trip-form";
import { Card, CardContent } from "@/components/ui/card";

export const metadata: Metadata = { title: "Nouveau voyage" };

export default function NewTripPage() {
  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <PageHeader title="Nouveau voyage" description="Les destinations et activités s'ajoutent ensuite depuis la page du voyage." />
      <Card>
        <CardContent>
          <TripForm action={createTrip} submitLabel="Créer le voyage" cancelHref="/trips" />
        </CardContent>
      </Card>
    </div>
  );
}
