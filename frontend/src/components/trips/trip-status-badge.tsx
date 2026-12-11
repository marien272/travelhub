import { Badge } from "@/components/ui/badge";
import type { TripStatus } from "@/types/travelhub";

const VARIANTS: Record<TripStatus, "secondary" | "default" | "success" | "outline" | "destructive"> = {
  draft: "secondary",
  planned: "default",
  ongoing: "success",
  completed: "outline",
  cancelled: "destructive",
};

export function TripStatusBadge({ status, label }: { status: TripStatus; label: string }) {
  return <Badge variant={VARIANTS[status]}>{label}</Badge>;
}
