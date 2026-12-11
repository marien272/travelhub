import type { ReactNode } from "react";

import { Label } from "@/components/ui/label";
import { cn } from "@/lib/utils";

interface FormFieldProps {
  id: string;
  label: string;
  errors?: string[];
  hint?: string;
  className?: string;
  children: ReactNode;
}

export function FormField({ id, label, errors, hint, className, children }: FormFieldProps) {
  return (
    <div className={cn("grid gap-2", className)}>
      <Label htmlFor={id}>{label}</Label>
      {children}
      {hint && !errors?.length ? <p className="text-xs text-muted-foreground">{hint}</p> : null}
      {errors?.map((error) => (
        <p key={error} id={`${id}-error`} className="text-sm text-destructive">
          {error}
        </p>
      ))}
    </div>
  );
}
