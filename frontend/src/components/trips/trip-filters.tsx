"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useState, useTransition, type FormEvent } from "react";
import { Search } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { NativeSelect } from "@/components/ui/native-select";
import { STATUS_OPTIONS } from "@/types/travelhub";

const ORDERINGS = [
  { value: "start_date", label: "Départ le plus proche" },
  { value: "-start_date", label: "Départ le plus lointain" },
  { value: "title", label: "Titre (A → Z)" },
  { value: "-total_cost", label: "Coût le plus élevé" },
  { value: "-created_at", label: "Créés récemment" },
];

export function TripFilters() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [pending, startTransition] = useTransition();
  const [search, setSearch] = useState(searchParams.get("search") ?? "");

  function update(changes: Record<string, string>) {
    const params = new URLSearchParams(searchParams.toString());
    for (const [key, value] of Object.entries(changes)) {
      if (value) params.set(key, value);
      else params.delete(key);
    }
    params.delete("page");
    startTransition(() => router.push(`/trips?${params.toString()}`));
  }

  function handleSearch(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    update({ search: search.trim() });
  }

  return (
    <div className="grid gap-3 rounded-xl border bg-card p-4 md:grid-cols-[1fr_auto_auto]" aria-busy={pending}>
      <form onSubmit={handleSearch} className="flex gap-2" role="search">
        <Input
          aria-label="Rechercher un voyage"
          placeholder="Rechercher par titre ou description"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />
        <Button type="submit" variant="secondary" aria-label="Rechercher">
          <Search />
        </Button>
      </form>
      <NativeSelect
        aria-label="Filtrer par statut"
        value={searchParams.get("status") ?? ""}
        onChange={(event) => update({ status: event.target.value })}
      >
        <option value="">Tous les statuts</option>
        {STATUS_OPTIONS.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </NativeSelect>
      <NativeSelect
        aria-label="Trier"
        value={searchParams.get("ordering") ?? "start_date"}
        onChange={(event) => update({ ordering: event.target.value })}
      >
        {ORDERINGS.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </NativeSelect>
    </div>
  );
}
