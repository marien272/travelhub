"use client";

import { useRouter } from "next/navigation";
import { useRef, useState, useTransition, type ChangeEvent } from "react";
import { ImageUp } from "lucide-react";

import { Button } from "@/components/ui/button";

const ACCEPTED = ["image/jpeg", "image/png", "image/webp"];
const MAX_SIZE = 5 * 1024 * 1024;

interface ImageUploaderProps {
  target: "trip" | "destination";
  id: string;
  label?: string;
}

export function ImageUploader({ target, id, label = "Ajouter une image" }: ImageUploaderProps) {
  const router = useRouter();
  const inputRef = useRef<HTMLInputElement>(null);
  const [uploading, setUploading] = useState(false);
  const [, startTransition] = useTransition();
  const [error, setError] = useState<string>();
  const [success, setSuccess] = useState(false);

  async function handleChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    setSuccess(false);

    if (!ACCEPTED.includes(file.type)) {
      setError("Format accepté : JPEG, PNG ou WebP.");
      return;
    }
    if (file.size > MAX_SIZE) {
      setError("L'image ne doit pas dépasser 5 Mo.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);
    formData.append("target", target);
    formData.append("id", id);

    setError(undefined);
    setUploading(true);
    try {
      const response = await fetch("/api/upload", { method: "POST", body: formData });
      const body = await response.json().catch(() => null);
      if (!response.ok) {
        setError(body?.message ?? "L'envoi de l'image a échoué.");
        return;
      }
      setSuccess(true);
      startTransition(() => router.refresh());
    } catch {
      setError("Impossible de joindre le serveur.");
    } finally {
      setUploading(false);
    }
  }

  return (
    <div className="flex flex-col items-start gap-1">
      <input
        ref={inputRef}
        type="file"
        accept={ACCEPTED.join(",")}
        className="sr-only"
        onChange={handleChange}
        aria-label={label}
        data-testid="image-input"
      />
      <Button type="button" variant="secondary" size="sm" disabled={uploading} onClick={() => inputRef.current?.click()}>
        <ImageUp /> {uploading ? "Envoi en cours…" : label}
      </Button>
      {error ? (
        <p role="alert" className="text-xs text-destructive">
          {error}
        </p>
      ) : null}
      {success ? <p className="text-xs text-success">Image enregistrée.</p> : null}
    </div>
  );
}
