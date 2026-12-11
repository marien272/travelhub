"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { CloudSun, Droplets, Globe2, RefreshCw, Wind } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { formatDate } from "@/lib/utils";
import type { DestinationDetails } from "@/types/travelhub";

type LoadState =
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "success"; data: DestinationDetails };

export function WeatherPanel({ destinationId }: { destinationId: string }) {
  const [state, setState] = useState<LoadState>({ status: "loading" });

  const load = useCallback(async () => {
    setState({ status: "loading" });
    try {
      const response = await fetch(`/api/destinations/${destinationId}/details`, { cache: "no-store" });
      const body = await response.json().catch(() => null);
      if (!response.ok) {
        setState({ status: "error", message: body?.message ?? "Impossible de charger les informations enrichies." });
        return;
      }
      setState({ status: "success", data: body as DestinationDetails });
    } catch {
      setState({ status: "error", message: "Impossible de joindre le serveur." });
    }
  }, [destinationId]);

  useEffect(() => {
    load();
  }, [load]);

  if (state.status === "loading") {
    return (
      <div className="grid gap-4 lg:grid-cols-2" aria-label="Chargement des informations enrichies">
        <Skeleton className="h-64" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  if (state.status === "error") {
    return (
      <div role="alert" className="flex flex-col items-start gap-3 rounded-xl border border-destructive/30 bg-destructive/5 p-4">
        <p className="text-sm text-destructive">{state.message}</p>
        <Button variant="outline" size="sm" onClick={load}>
          <RefreshCw /> Réessayer
        </Button>
      </div>
    );
  }

  const { weather, country, summary, errors } = state.data;

  return (
    <div className="grid gap-4 lg:grid-cols-2">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <CloudSun className="size-5 text-primary" /> Météo — Open-Meteo
          </CardTitle>
          <CardDescription>
            {weather?.period === "sejour" ? "Prévisions pour les dates du séjour" : "Prévisions des prochains jours"}
            {summary.timezone ? ` · ${summary.timezone}` : ""}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {weather ? (
            <>
              {weather.current ? (
                <div className="flex flex-wrap items-end gap-x-6 gap-y-2">
                  <p className="text-4xl font-bold">{Math.round(weather.current.temperature ?? 0)} °C</p>
                  <div className="text-sm text-muted-foreground">
                    <p className="font-medium text-foreground">{weather.current.conditions}</p>
                    <p className="flex items-center gap-3">
                      <span className="flex items-center gap-1">
                        <Wind className="size-4" /> {weather.current.wind_speed ?? "—"} km/h
                      </span>
                      <span className="flex items-center gap-1">
                        <Droplets className="size-4" /> {weather.current.humidity ?? "—"} %
                      </span>
                    </p>
                  </div>
                </div>
              ) : null}
              {weather.note ? <p className="text-xs text-muted-foreground">{weather.note}</p> : null}
              <ul className="divide-y text-sm">
                {weather.daily.slice(0, 7).map((day) => (
                  <li key={day.date} className="flex items-center justify-between gap-3 py-1.5">
                    <span className="w-32 shrink-0">{formatDate(day.date)}</span>
                    <span className="flex-1 truncate text-muted-foreground">{day.conditions}</span>
                    <span className="font-medium">
                      {Math.round(day.temperature_min ?? 0)}° / {Math.round(day.temperature_max ?? 0)}°
                    </span>
                  </li>
                ))}
              </ul>
            </>
          ) : (
            <p className="text-sm text-muted-foreground">{errors.weather ?? errors.geolocation ?? "Météo indisponible."}</p>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Globe2 className="size-5 text-primary" /> Pays — Countries GraphQL
          </CardTitle>
          <CardDescription>Informations complémentaires sur le pays</CardDescription>
        </CardHeader>
        <CardContent>
          {country ? (
            <dl className="grid grid-cols-[auto_1fr] gap-x-6 gap-y-2 text-sm">
              <dt className="text-muted-foreground">Pays</dt>
              <dd className="font-medium">
                {country.emoji} {country.name}
              </dd>
              <dt className="text-muted-foreground">Capitale</dt>
              <dd>{country.capital ?? "—"}</dd>
              <dt className="text-muted-foreground">Continent</dt>
              <dd>{country.continent?.name ?? "—"}</dd>
              <dt className="text-muted-foreground">Monnaie</dt>
              <dd>{country.currency ?? "—"}</dd>
              <dt className="text-muted-foreground">Langues</dt>
              <dd>{country.languages.map((language) => language.name).join(", ") || "—"}</dd>
              <dt className="text-muted-foreground">Indicatif</dt>
              <dd>+{country.phone_prefix ?? "—"}</dd>
            </dl>
          ) : (
            <p className="text-sm text-muted-foreground">{errors.country ?? "Informations sur le pays indisponibles."}</p>
          )}
          {country ? (
            <Button asChild variant="link" className="mt-3 px-0">
              <Link href={`/countries/${country.code}`}>Voir la fiche du pays</Link>
            </Button>
          ) : null}
        </CardContent>
      </Card>
    </div>
  );
}
