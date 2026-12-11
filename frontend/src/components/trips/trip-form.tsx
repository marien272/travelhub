"use client";

import Link from "next/link";

import { FormAlert } from "@/components/common/form-alert";
import { FormField } from "@/components/common/form-field";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { NativeSelect } from "@/components/ui/native-select";
import { Textarea } from "@/components/ui/textarea";
import { useFormSubmit } from "@/hooks/use-form-submit";
import { tripSchema } from "@/lib/validation";
import { STATUS_OPTIONS, type FormState, type Trip } from "@/types/travelhub";

interface TripFormProps {
  action: (formData: FormData) => Promise<FormState | void>;
  trip?: Pick<Trip, "title" | "description" | "start_date" | "end_date" | "status" | "budget">;
  submitLabel: string;
  cancelHref: string;
}

export function TripForm({ action, trip, submitLabel, cancelHref }: TripFormProps) {
  const { pending, errors, message, handleSubmit } = useFormSubmit(tripSchema, action);

  return (
    <form onSubmit={handleSubmit} noValidate className="grid gap-5" aria-label="Formulaire de voyage">
      <FormAlert message={message} errors={errors} />

      <FormField id="title" label="Titre" errors={errors.title}>
        <Input id="title" name="title" defaultValue={trip?.title} aria-invalid={!!errors.title} placeholder="Escapade en Gaspésie" />
      </FormField>

      <FormField id="description" label="Description" errors={errors.description}>
        <Textarea id="description" name="description" defaultValue={trip?.description} rows={3} />
      </FormField>

      <div className="grid gap-5 sm:grid-cols-2">
        <FormField id="start_date" label="Date de début" errors={errors.start_date}>
          <Input id="start_date" name="start_date" type="date" defaultValue={trip?.start_date} aria-invalid={!!errors.start_date} />
        </FormField>
        <FormField id="end_date" label="Date de fin" errors={errors.end_date}>
          <Input id="end_date" name="end_date" type="date" defaultValue={trip?.end_date} aria-invalid={!!errors.end_date} />
        </FormField>
      </div>

      <div className="grid gap-5 sm:grid-cols-2">
        <FormField id="status" label="Statut" errors={errors.status}>
          <NativeSelect id="status" name="status" defaultValue={trip?.status ?? "draft"}>
            {STATUS_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </NativeSelect>
        </FormField>
        <FormField id="budget" label="Budget ($)" errors={errors.budget} hint="Facultatif">
          <Input
            id="budget"
            name="budget"
            type="number"
            min="0"
            step="0.01"
            inputMode="decimal"
            defaultValue={trip?.budget ?? ""}
            aria-invalid={!!errors.budget}
          />
        </FormField>
      </div>

      <div className="flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
        <Button asChild variant="outline">
          <Link href={cancelHref}>Annuler</Link>
        </Button>
        <Button type="submit" disabled={pending}>
          {pending ? "Enregistrement…" : submitLabel}
        </Button>
      </div>
    </form>
  );
}
