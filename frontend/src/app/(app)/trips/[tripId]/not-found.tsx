import Link from "next/link";

import { EmptyState } from "@/components/common/empty-state";
import { Button } from "@/components/ui/button";

export default function TripNotFound() {
  return (
    <EmptyState
      title="Voyage introuvable"
      description="Ce voyage n'existe pas ou vous n'en êtes pas participant."
      action={
        <Button asChild>
          <Link href="/trips">Retour à mes voyages</Link>
        </Button>
      }
    />
  );
}
