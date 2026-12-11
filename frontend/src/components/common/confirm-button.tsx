"use client";

import { useState, useTransition, type ReactNode } from "react";

import { Button } from "@/components/ui/button";
import type { FormState } from "@/types/travelhub";

interface ConfirmButtonProps {
  action: () => Promise<FormState | void>;
  confirmMessage: string;
  children: ReactNode;
  variant?: "destructive" | "outline" | "ghost";
  size?: "default" | "sm" | "icon";
  label?: string;
}

export function ConfirmButton({ action, confirmMessage, children, variant = "destructive", size = "sm", label }: ConfirmButtonProps) {
  const [pending, startTransition] = useTransition();
  const [error, setError] = useState<string>();

  function handleClick() {
    if (!window.confirm(confirmMessage)) return;
    setError(undefined);
    startTransition(async () => {
      const result = await action();
      if (result && !result.ok) setError(result.message);
    });
  }

  return (
    <span className="inline-flex flex-col items-start gap-1">
      <Button type="button" variant={variant} size={size} onClick={handleClick} disabled={pending} aria-label={label}>
        {pending ? "Suppression…" : children}
      </Button>
      {error ? (
        <span role="alert" className="text-xs text-destructive">
          {error}
        </span>
      ) : null}
    </span>
  );
}
