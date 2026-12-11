import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ChevronLeft } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { apiRequest } from "@/lib/api/client";
import { ApiError } from "@/lib/api/errors";
import { API_URL } from "@/lib/config";
import type { CountryInfo } from "@/types/travelhub";

export const revalidate = 86400;
export const dynamicParams = true;

export async function generateStaticParams() {
  return [];
}

type Params = { params: Promise<{ code: string }> };

async function getCountry(code: string) {
  try {
    return await apiRequest<CountryInfo>(API_URL, `/api/integrations/countries/${code}/`, { revalidate });
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) notFound();
    throw error;
  }
}

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const { code } = await params;
  return { title: `Pays ${code.toUpperCase()}` };
}

export default async function CountryPage({ params }: Params) {
  const { code } = await params;
  if (!/^[a-zA-Z]{2}$/.test(code)) notFound();
  const country = await getCountry(code.toUpperCase());

  const rows = [
    ["Nom local", country.native_name],
    ["Capitale", country.capital],
    ["Continent", country.continent?.name],
    ["Monnaie", country.currencies.join(", ") || country.currency],
    ["Langues", country.languages.map((language) => language.name).join(", ")],
    ["Indicatif téléphonique", country.phone_prefix ? `+${country.phone_prefix}` : null],
  ];

  return (
    <main className="mx-auto max-w-2xl space-y-6 px-4 py-10">
      <Link href="/dashboard" className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground">
        <ChevronLeft className="size-4" /> TravelHub
      </Link>
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-3 text-2xl">
            <span className="text-4xl">{country.emoji}</span> {country.name}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <dl className="grid grid-cols-[auto_1fr] gap-x-8 gap-y-3">
            {rows.map(([label, value]) => (
              <div key={label} className="contents">
                <dt className="text-muted-foreground">{label}</dt>
                <dd className="font-medium">{value || "—"}</dd>
              </div>
            ))}
          </dl>
          <p className="mt-6 text-xs text-muted-foreground">
            Source : Countries GraphQL, via l&apos;API TravelHub. Page régénérée au plus une fois par jour (ISR).
          </p>
        </CardContent>
      </Card>
    </main>
  );
}
