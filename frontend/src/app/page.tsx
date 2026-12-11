import Link from "next/link";
import { CloudSun, Globe2, MapPinned, Plane, Users } from "lucide-react";

import { Button } from "@/components/ui/button";

const FEATURES = [
  { icon: MapPinned, title: "Itinéraires complets", text: "Voyages, destinations et activités reliés entre eux." },
  { icon: CloudSun, title: "Météo en direct", text: "Prévisions Open-Meteo pour les dates de votre séjour." },
  { icon: Globe2, title: "Infos sur les pays", text: "Capitale, monnaie et langues grâce à Countries GraphQL." },
  { icon: Users, title: "Voyages partagés", text: "Propriétaire, éditeurs et lecteurs sur un même voyage." },
];

export default function HomePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-6xl flex-col px-4">
      <header className="flex items-center justify-between py-6">
        <span className="flex items-center gap-2 text-lg font-bold text-primary">
          <Plane className="size-5" /> TravelHub
        </span>
        <Button asChild variant="outline" size="sm">
          <Link href="/login">Connexion</Link>
        </Button>
      </header>

      <section className="flex flex-1 flex-col items-center justify-center gap-6 py-16 text-center">
        <h1 className="max-w-3xl text-4xl font-bold tracking-tight sm:text-5xl">
          Planifiez vos voyages, de la destination à la dernière activité.
        </h1>
        <p className="max-w-xl text-lg text-muted-foreground">
          TravelHub réunit vos itinéraires, votre budget, la météo et les informations utiles sur chaque pays.
        </p>
        <div className="flex flex-wrap justify-center gap-3">
          <Button asChild size="lg">
            <Link href="/register">Créer un compte</Link>
          </Button>
          <Button asChild size="lg" variant="outline">
            <Link href="/login">J&apos;ai déjà un compte</Link>
          </Button>
        </div>
      </section>

      <section className="grid gap-4 pb-16 sm:grid-cols-2 lg:grid-cols-4">
        {FEATURES.map(({ icon: Icon, title, text }) => (
          <div key={title} className="rounded-xl border bg-card p-5">
            <Icon className="mb-3 size-6 text-primary" />
            <h2 className="font-semibold">{title}</h2>
            <p className="mt-1 text-sm text-muted-foreground">{text}</p>
          </div>
        ))}
      </section>
    </main>
  );
}
