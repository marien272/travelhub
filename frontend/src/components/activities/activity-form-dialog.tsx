"use client";

import { useState, type ReactNode } from "react";

import { FormAlert } from "@/components/common/form-alert";
import { FormField } from "@/components/common/form-field";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { NativeSelect } from "@/components/ui/native-select";
import { Textarea } from "@/components/ui/textarea";
import { useFormSubmit } from "@/hooks/use-form-submit";
import { activitySchema, type DateRange } from "@/lib/validation";
import { CATEGORY_OPTIONS, type Activity, type FormState } from "@/types/travelhub";

interface Props {
  action: (formData: FormData) => Promise<FormState | void>;
  dates: DateRange;
  activity?: Pick<Activity, "name" | "description" | "category" | "date" | "startTime" | "cost">;
  trigger: ReactNode;
  title: string;
}

export function ActivityForm({ action, dates, activity, onDone }: Omit<Props, "trigger" | "title"> & { onDone?: () => void }) {
  const { pending, errors, message, handleSubmit } = useFormSubmit(activitySchema(dates), action, { onSuccess: onDone });

  return (
    <form onSubmit={handleSubmit} noValidate className="grid gap-4" aria-label="Formulaire d'activité">
      <FormAlert message={message} errors={errors} />
      <FormField id="name" label="Nom" errors={errors.name}>
        <Input id="name" name="name" defaultValue={activity?.name} aria-invalid={!!errors.name} />
      </FormField>
      <div className="grid gap-4 sm:grid-cols-2">
        <FormField id="category" label="Catégorie" errors={errors.category}>
          <NativeSelect id="category" name="category" defaultValue={activity?.category ?? "culture"}>
            {CATEGORY_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </NativeSelect>
        </FormField>
        <FormField id="cost" label="Coût ($)" errors={errors.cost}>
          <Input
            id="cost"
            name="cost"
            type="number"
            min="0"
            step="0.01"
            defaultValue={activity?.cost ?? "0"}
            aria-invalid={!!errors.cost}
          />
        </FormField>
        <FormField id="date" label="Date" errors={errors.date}>
          <Input
            id="date"
            name="date"
            type="date"
            min={dates.start}
            max={dates.end}
            defaultValue={activity?.date ?? dates.start}
            aria-invalid={!!errors.date}
          />
        </FormField>
        <FormField id="start_time" label="Heure" errors={errors.start_time} hint="Facultatif">
          <Input id="start_time" name="start_time" type="time" defaultValue={activity?.startTime?.slice(0, 5) ?? ""} />
        </FormField>
      </div>
      <FormField id="description" label="Description" errors={errors.description}>
        <Textarea id="description" name="description" defaultValue={activity?.description} rows={2} />
      </FormField>
      <div className="flex justify-end">
        <Button type="submit" disabled={pending}>
          {pending ? "Enregistrement…" : "Enregistrer"}
        </Button>
      </div>
    </form>
  );
}

export function ActivityFormDialog({ trigger, title, ...props }: Props) {
  const [open, setOpen] = useState(false);
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>{trigger}</DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{title}</DialogTitle>
          <DialogDescription>
            Entre le {props.dates.start} et le {props.dates.end}.
          </DialogDescription>
        </DialogHeader>
        <ActivityForm {...props} onDone={() => setOpen(false)} />
      </DialogContent>
    </Dialog>
  );
}
