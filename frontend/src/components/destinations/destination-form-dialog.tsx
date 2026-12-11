"use client";

import { useState, type ReactNode } from "react";

import { FormAlert } from "@/components/common/form-alert";
import { FormField } from "@/components/common/form-field";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { useFormSubmit } from "@/hooks/use-form-submit";
import { destinationSchema, type DateRange } from "@/lib/validation";
import type { Destination, FormState } from "@/types/travelhub";

interface Props {
  action: (formData: FormData) => Promise<FormState | void>;
  tripDates: DateRange;
  destination?: Pick<Destination, "city" | "country" | "arrivalDate" | "departureDate" | "notes">;
  trigger: ReactNode;
  title: string;
}

function DestinationForm({ action, tripDates, destination, onDone }: Omit<Props, "trigger" | "title"> & { onDone: () => void }) {
  const { pending, errors, message, handleSubmit } = useFormSubmit(destinationSchema(tripDates), action, {
    onSuccess: onDone,
  });

  return (
    <form onSubmit={handleSubmit} noValidate className="grid gap-4">
      <FormAlert message={message} errors={errors} />
      <div className="grid gap-4 sm:grid-cols-2">
        <FormField id="city" label="Ville" errors={errors.city}>
          <Input id="city" name="city" defaultValue={destination?.city} aria-invalid={!!errors.city} />
        </FormField>
        <FormField id="country" label="Pays" errors={errors.country}>
          <Input id="country" name="country" defaultValue={destination?.country} aria-invalid={!!errors.country} />
        </FormField>
        <FormField id="arrival_date" label="Arrivée" errors={errors.arrival_date}>
          <Input
            id="arrival_date"
            name="arrival_date"
            type="date"
            min={tripDates.start}
            max={tripDates.end}
            defaultValue={destination?.arrivalDate ?? tripDates.start}
            aria-invalid={!!errors.arrival_date}
          />
        </FormField>
        <FormField id="departure_date" label="Départ" errors={errors.departure_date}>
          <Input
            id="departure_date"
            name="departure_date"
            type="date"
            min={tripDates.start}
            max={tripDates.end}
            defaultValue={destination?.departureDate ?? tripDates.end}
            aria-invalid={!!errors.departure_date}
          />
        </FormField>
      </div>
      <FormField id="notes" label="Notes" errors={errors.notes}>
        <Textarea id="notes" name="notes" defaultValue={destination?.notes} rows={3} />
      </FormField>
      <div className="flex justify-end">
        <Button type="submit" disabled={pending}>
          {pending ? "Enregistrement…" : "Enregistrer"}
        </Button>
      </div>
    </form>
  );
}

export function DestinationFormDialog({ trigger, title, ...props }: Props) {
  const [open, setOpen] = useState(false);
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>{trigger}</DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{title}</DialogTitle>
          <DialogDescription>
            Les dates doivent rester entre le {props.tripDates.start} et le {props.tripDates.end}.
          </DialogDescription>
        </DialogHeader>
        <DestinationForm {...props} onDone={() => setOpen(false)} />
      </DialogContent>
    </Dialog>
  );
}
