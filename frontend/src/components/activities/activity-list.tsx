import { Clock, Pencil, Trash2 } from "lucide-react";

import { createActivity, deleteActivity, updateActivity } from "@/actions/activities";
import { ConfirmButton } from "@/components/common/confirm-button";
import { EmptyState } from "@/components/common/empty-state";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { formatDate, formatMoney } from "@/lib/utils";
import type { DateRange } from "@/lib/validation";
import type { Activity } from "@/types/travelhub";

import { ActivityFormDialog } from "./activity-form-dialog";

interface ActivityListProps {
  tripId: string;
  destinationId: string;
  dates: DateRange;
  activities: Activity[];
  canEdit: boolean;
}

export function ActivityList({ tripId, destinationId, dates, activities, canEdit }: ActivityListProps) {
  const addButton = canEdit ? (
    <ActivityFormDialog
      title="Nouvelle activité"
      dates={dates}
      action={createActivity.bind(null, tripId, destinationId, dates)}
      trigger={<Button size="sm">Ajouter une activité</Button>}
    />
  ) : null;

  return (
    <section className="space-y-4" aria-labelledby="activities-title">
      <div className="flex items-center justify-between gap-2">
        <h2 id="activities-title" className="text-xl font-semibold">
          Activités
        </h2>
        {activities.length ? addButton : null}
      </div>

      {activities.length === 0 ? (
        <EmptyState
          title="Aucune activité pour le moment"
          description={canEdit ? "Ajoutez une première activité à cette destination." : "Aucune activité n'est prévue."}
          action={addButton}
        />
      ) : (
        <ul className="divide-y rounded-xl border bg-card">
          {activities.map((activity) => (
            <li key={activity.id} className="flex flex-col gap-3 p-4 sm:flex-row sm:items-center">
              <div className="min-w-0 flex-1 space-y-1">
                <div className="flex flex-wrap items-center gap-2">
                  <p className="font-medium">{activity.name}</p>
                  <Badge variant="secondary">{activity.categoryLabel}</Badge>
                </div>
                <p className="flex items-center gap-1.5 text-sm text-muted-foreground">
                  <Clock className="size-4" /> {formatDate(activity.date)}
                  {activity.startTime ? ` à ${activity.startTime.slice(0, 5)}` : ""} · {formatMoney(activity.cost)}
                </p>
                {activity.description ? <p className="text-sm">{activity.description}</p> : null}
              </div>
              {canEdit ? (
                <div className="flex gap-2">
                  <ActivityFormDialog
                    title="Modifier l'activité"
                    dates={dates}
                    activity={activity}
                    action={updateActivity.bind(null, tripId, destinationId, activity.id, dates)}
                    trigger={
                      <Button size="sm" variant="outline" aria-label={`Modifier ${activity.name}`}>
                        <Pencil />
                      </Button>
                    }
                  />
                  <ConfirmButton
                    action={deleteActivity.bind(null, tripId, destinationId, activity.id)}
                    confirmMessage={`Supprimer l'activité « ${activity.name} » ?`}
                    label={`Supprimer ${activity.name}`}
                  >
                    <Trash2 />
                  </ConfirmButton>
                </div>
              ) : null}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
