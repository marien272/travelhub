import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";
import { CalendarCheck, ListChecks, MapPin, Plus, Wallet } from "lucide-react";

import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { TripCard } from "@/components/trips/trip-card";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { getMe, getTripStats, listTrips } from "@/lib/api/rest";
import { formatMoney } from "@/lib/utils";

export const metadata: Metadata = { title: "Tableau de bord" };

async function StatsCards() {
  const stats = await getTripStats();
  const items = [
    { label: "Voyages", value: stats.trips, icon: CalendarCheck },
    { label: "Destinations", value: stats.destinations, icon: MapPin },
    { label: "Activités", value: stats.activities, icon: ListChecks },
    { label: "Coût des activités", value: formatMoney(stats.total_cost), icon: Wallet },
  ];
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {items.map(({ label, value, icon: Icon }) => (
        <Card key={label} className="gap-2 py-5">
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle className="text-sm font-medium text-muted-foreground">{label}</CardTitle>
            <Icon className="size-4 text-muted-foreground" />
          </CardHeader>
          <CardContent className="text-2xl font-bold">{value}</CardContent>
        </Card>
      ))}
    </div>
  );
}

async function UpcomingTrips() {
  const today = new Date().toISOString().slice(0, 10);
  const { results } = await listTrips({ ordering: "start_date", start_after: today });
  if (results.length === 0) {
    return (
      <EmptyState
        title="Aucun voyage à venir"
        description="Créez votre prochain voyage pour le voir apparaître ici."
        action={
          <Button asChild>
            <Link href="/trips/new">
              <Plus /> Nouveau voyage
            </Link>
          </Button>
        }
      />
    );
  }
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {results.slice(0, 3).map((trip) => (
        <TripCard key={trip.id} trip={trip} />
      ))}
    </div>
  );
}

export default async function DashboardPage() {
  const user = await getMe();
  return (
    <div className="space-y-8">
      <PageHeader
        title={`Bonjour ${user.first_name || user.username} 👋`}
        description="Voici un aperçu de vos voyages TravelHub."
        actions={
          <>
            <Button asChild variant="outline">
              <Link href="/trips">Tous mes voyages</Link>
            </Button>
            <Button asChild>
              <Link href="/trips/new">
                <Plus /> Nouveau voyage
              </Link>
            </Button>
          </>
        }
      />

      <Suspense fallback={<div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">{[0, 1, 2, 3].map((i) => <Skeleton key={i} className="h-28" />)}</div>}>
        <StatsCards />
      </Suspense>

      <section className="space-y-4">
        <h2 className="text-xl font-semibold">Prochains départs</h2>
        <Suspense fallback={<div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{[0, 1, 2].map((i) => <Skeleton key={i} className="h-64" />)}</div>}>
          <UpcomingTrips />
        </Suspense>
      </section>
    </div>
  );
}
