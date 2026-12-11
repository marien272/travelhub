import Image from "next/image";
import Link from "next/link";
import { CalendarDays, ChevronRight, ListChecks } from "lucide-react";

import { formatDateRange, formatMoney } from "@/lib/utils";
import type { Destination } from "@/types/travelhub";

export function DestinationCard({ tripId, destination, index }: { tripId: string; destination: Destination; index: number }) {
  return (
    <li>
      <Link
        href={`/trips/${tripId}/destinations/${destination.id}`}
        className="flex items-center gap-4 rounded-xl border bg-card p-3 transition-colors hover:bg-accent/60"
      >
        <div className="relative flex size-16 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-sky-50 text-lg font-bold text-primary">
          {destination.imageUrl ? (
            <Image src={destination.imageUrl} alt="" fill sizes="64px" className="object-cover" />
          ) : (
            index + 1
          )}
        </div>
        <div className="min-w-0 flex-1 space-y-1">
          <p className="truncate font-semibold">
            {destination.city}, {destination.country}
          </p>
          <p className="flex items-center gap-1.5 text-sm text-muted-foreground">
            <CalendarDays className="size-4" /> {formatDateRange(destination.arrivalDate, destination.departureDate)}
          </p>
          <p className="flex items-center gap-1.5 text-sm text-muted-foreground">
            <ListChecks className="size-4" /> {destination.activitiesCount} activité
            {destination.activitiesCount > 1 ? "s" : ""} · {formatMoney(destination.totalCost)}
          </p>
        </div>
        <ChevronRight className="size-5 text-muted-foreground" />
      </Link>
    </li>
  );
}
