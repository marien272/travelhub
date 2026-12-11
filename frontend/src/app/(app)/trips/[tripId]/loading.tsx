import { Skeleton } from "@/components/ui/skeleton";

export default function Loading() {
  return (
    <div className="space-y-8" aria-label="Chargement du voyage">
      <Skeleton className="h-4 w-28" />
      <Skeleton className="h-80 rounded-2xl" />
      <div className="grid gap-8 lg:grid-cols-[1fr_320px]">
        <Skeleton className="h-64" />
        <Skeleton className="h-64" />
      </div>
    </div>
  );
}
