"use client";

import Link from "next/link";
import { useEffect } from "react";

import { ErrorPanel } from "@/components/common/error-panel";
import { Button } from "@/components/ui/button";

export default function AppError({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  useEffect(() => {
    console.error(error);
  }, [error]);

  return (
    <ErrorPanel
      title="Impossible de charger cette page"
      message="Le serveur TravelHub n'a pas pu répondre ou a renvoyé une erreur. Vérifiez votre connexion puis réessayez."
      action={
        <div className="flex gap-2">
          <Button onClick={reset}>Réessayer</Button>
          <Button asChild variant="outline">
            <Link href="/dashboard">Tableau de bord</Link>
          </Button>
        </div>
      }
    />
  );
}
