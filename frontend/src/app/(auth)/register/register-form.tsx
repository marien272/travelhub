"use client";

import Link from "next/link";

import { register } from "@/actions/auth";
import { FormAlert } from "@/components/common/form-alert";
import { FormField } from "@/components/common/form-field";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { useFormSubmit } from "@/hooks/use-form-submit";
import { registerSchema } from "@/lib/validation";

export function RegisterForm() {
  const { pending, errors, message, handleSubmit } = useFormSubmit(registerSchema, register);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-xl">Créer un compte</CardTitle>
        <CardDescription>Commencez à planifier vos voyages.</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} noValidate className="grid gap-4">
          <FormAlert message={message} errors={errors} />
          <div className="grid gap-4 sm:grid-cols-2">
            <FormField id="first_name" label="Prénom" errors={errors.first_name}>
              <Input id="first_name" name="first_name" autoComplete="given-name" />
            </FormField>
            <FormField id="last_name" label="Nom" errors={errors.last_name}>
              <Input id="last_name" name="last_name" autoComplete="family-name" />
            </FormField>
          </div>
          <FormField id="username" label="Nom d'utilisateur" errors={errors.username}>
            <Input id="username" name="username" autoComplete="username" aria-invalid={!!errors.username} />
          </FormField>
          <FormField id="email" label="Courriel" errors={errors.email}>
            <Input id="email" name="email" type="email" autoComplete="email" aria-invalid={!!errors.email} />
          </FormField>
          <FormField id="password" label="Mot de passe" errors={errors.password}>
            <Input id="password" name="password" type="password" autoComplete="new-password" aria-invalid={!!errors.password} />
          </FormField>
          <FormField id="password_confirm" label="Confirmation" errors={errors.password_confirm}>
            <Input
              id="password_confirm"
              name="password_confirm"
              type="password"
              autoComplete="new-password"
              aria-invalid={!!errors.password_confirm}
            />
          </FormField>
          <Button type="submit" disabled={pending} className="w-full">
            {pending ? "Création…" : "Créer mon compte"}
          </Button>
        </form>
      </CardContent>
      <CardFooter className="justify-center text-sm text-muted-foreground">
        Déjà inscrit ?&nbsp;
        <Link href="/login" className="font-medium text-primary hover:underline">
          Se connecter
        </Link>
      </CardFooter>
    </Card>
  );
}
