import { CircleAlert } from "lucide-react";

import { Alert, AlertDescription } from "@/components/ui/alert";
import type { FieldErrors } from "@/types/travelhub";

const KNOWN_GLOBAL_KEYS = ["non_field_errors", "form", "detail", "trip", "destination"];

export function FormAlert({ message, errors }: { message?: string; errors?: FieldErrors }) {
  const globalErrors = KNOWN_GLOBAL_KEYS.flatMap((key) => errors?.[key] ?? []);
  if (!message && !globalErrors.length) return null;
  return (
    <Alert variant="destructive">
      <CircleAlert />
      <AlertDescription>
        {message ? <p>{message}</p> : null}
        {globalErrors.map((error) => (
          <p key={error}>{error}</p>
        ))}
      </AlertDescription>
    </Alert>
  );
}
