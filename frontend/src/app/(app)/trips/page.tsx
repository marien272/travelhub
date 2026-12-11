import type { Metadata } from "next";
import Link from "next/link";
import { Plus } from "lucide-react";

import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { TripCard } from "@/components/trips/trip-card";
import { TripFilters } from "@/components/trips/trip-filters";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { listTrips, type TripFilters as Filters } from "@/lib/api/rest";

export const metadata: Metadata = { title: "Mes voyages" };

export default async function TripsPage({ searchParams }: { searchParams: Promise<Filters & { deleted?: string }> }) {
  const { deleted, ...filters } = await searchParams;
  const page = Number(filters.page ?? "1");
  const data = await listTrips({ ordering: "start_date", ...filters });
  const hasFilters = Boolean(filters.search || filters.status);

  function pageHref(target: number) {
    const params = new URLSearchParams(Object.entries(filters).filter(([, value]) => value) as [string, string][]);
    params.set("page", String(target));
    return `/trips?${params.toString()}`;
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Mes voyages"
        description={`${data.count} voyage${data.count > 1 ? "s" : ""}`}
        actions={
          <Button asChild>
            <Link href="/trips/new">
              <Plus /> Nouveau voyage
            </Link>
          </Button>
        }
      />

      {deleted ? (
        <Alert>
          <AlertDescription>Le voyage a été supprimé.</AlertDescription>
        </Alert>
      ) : null}

      <TripFilters />

      {data.results.length === 0 ? (
        <EmptyState
          title={hasFilters ? "Aucun voyage ne correspond à votre recherche" : "Vous n'avez encore aucun voyage"}
          description={hasFilters ? "Modifiez les filtres pour élargir la recherche." : "Créez votre premier voyage pour commencer."}
          action={
            hasFilters ? (
              <Button asChild variant="outline">
                <Link href="/trips">Effacer les filtres</Link>
              </Button>
            ) : (
              <Button asChild>
                <Link href="/trips/new">Créer un voyage</Link>
              </Button>
            )
          }
        />
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {data.results.map((trip) => (
            <TripCard key={trip.id} trip={trip} />
          ))}
        </div>
      )}

      {data.previous || data.next ? (
        <nav className="flex items-center justify-center gap-3" aria-label="Pagination">
          <Button asChild variant="outline" size="sm" disabled={!data.previous}>
            {data.previous ? <Link href={pageHref(page - 1)}>Précédent</Link> : <span>Précédent</span>}
          </Button>
          <span className="text-sm text-muted-foreground">Page {page}</span>
          <Button asChild variant="outline" size="sm" disabled={!data.next}>
            {data.next ? <Link href={pageHref(page + 1)}>Suivant</Link> : <span>Suivant</span>}
          </Button>
        </nav>
      ) : null}
    </div>
  );
}
