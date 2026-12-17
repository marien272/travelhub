import Image from "next/image";
import Link from "next/link";
import { CalendarDays, Luggage, MapPin, Wallet } from "lucide-react";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { formatDateRange, formatMoney } from "@/lib/utils";
import type { Trip } from "@/types/travelhub";

import { TripStatusBadge } from "./trip-status-badge";

export function TripCard({ trip }: { trip: Trip }) {
  return (
    <Link href={`/trips/${trip.id}`} className="group block focus-visible:outline-none">
      <Card className="h-full gap-4 overflow-hidden pt-0 transition-shadow group-hover:shadow-md group-focus-visible:ring-2 group-focus-visible:ring-ring">
        <div className="relative h-36 bg-gradient-to-br from-sky-100 to-indigo-100">
          {trip.cover_image_url ? (
            <Image src={trip.cover_image_url} alt="" fill sizes="(max-width: 768px) 100vw, 33vw" className="object-cover" />
          ) : (
            <div className="flex h-full items-center justify-center text-sky-700/40">
              <Luggage className="size-10" aria-hidden />
            </div>
          )}
        </div>
        <CardHeader>
          <div className="flex items-start justify-between gap-2">
            <CardTitle className="text-lg leading-snug">{trip.title}</CardTitle>
            <TripStatusBadge status={trip.status} label={trip.status_label} />
          </div>
          <CardDescription className="flex items-center gap-1.5">
            <CalendarDays className="size-4" /> {formatDateRange(trip.start_date, trip.end_date)}
          </CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap gap-x-4 gap-y-1 text-sm text-muted-foreground">
          <span className="flex items-center gap-1.5">
            <MapPin className="size-4" /> {trip.destinations_count} destination{trip.destinations_count > 1 ? "s" : ""}
          </span>
          <span className="flex items-center gap-1.5">
            <Wallet className="size-4" /> {formatMoney(trip.total_cost)}
            {trip.budget ? ` / ${formatMoney(trip.budget)}` : ""}
          </span>
        </CardContent>
      </Card>
    </Link>
  );
}
