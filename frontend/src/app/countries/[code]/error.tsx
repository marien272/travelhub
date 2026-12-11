"use client";

import Link from "next/link";

import { ErrorPanel } from "@/components/common/error-panel";
import { Button } from "@/components/ui/button";

export default function CountryError({ reset }: { reset: () => void }) {
  return (
    <main className="mx-auto max-w-2xl px-4 py-10">
      <ErrorPanel
        title="Informations sur le pays indisponibles"
        message="Le service Countries GraphQL ne répond pas pour le moment. Réessayez dans quelques instants."
        action={
          <div className="flex gap-2">
            <Button onClick={reset}>Réessayer</Button>
            <Button asChild variant="outline">
              <Link href="/dashboard">Tableau de bord</Link>
            </Button>
          </div>
        }
      />
    </main>
  );
}
