"use client";

import { useState, useTransition, type FormEvent } from "react";
import type { z } from "zod";

import { validateForm } from "@/lib/validation";
import type { FieldErrors, FormState } from "@/types/travelhub";

interface Options {
  onSuccess?: (state: FormState) => void;
}

export function useFormSubmit<T>(
  schema: z.ZodType<T> | null,
  action: (formData: FormData) => Promise<FormState | void>,
  options: Options = {},
) {
  const [pending, startTransition] = useTransition();
  const [errors, setErrors] = useState<FieldErrors>({});
  const [message, setMessage] = useState<string>();

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);

    if (schema) {
      const result = validateForm(schema, formData);
      if (!result.success) {
        setErrors(result.fieldErrors);
        setMessage("Veuillez corriger les champs indiqués.");
        return;
      }
    }

    setErrors({});
    setMessage(undefined);
    startTransition(async () => {
      try {
        const state = await action(formData);
        if (!state) return;
        if (state.ok) {
          options.onSuccess?.(state);
        } else {
          setErrors(state.fieldErrors ?? {});
          setMessage(state.message);
        }
      } catch (error) {
        if (error instanceof Error && "digest" in error && String(error.digest).startsWith("NEXT_REDIRECT")) {
          throw error;
        }
        setMessage("Impossible de contacter le serveur. Réessayez.");
      }
    });
  }

  return { pending, errors, message, handleSubmit };
}
