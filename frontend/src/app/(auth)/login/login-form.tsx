"use client";

import Link from "next/link";

import { login } from "@/actions/auth";
import { FormAlert } from "@/components/common/form-alert";
import { FormField } from "@/components/common/form-field";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { useFormSubmit } from "@/hooks/use-form-submit";
import { loginSchema } from "@/lib/validation";

export function LoginForm({ next, notice }: { next?: string; notice?: string }) {
  const { pending, errors, message, handleSubmit } = useFormSubmit(loginSchema, login);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-xl">Connexion</CardTitle>
        <CardDescription>Accédez à vos voyages TravelHub.</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} noValidate className="grid gap-4">
          {notice && !message ? (
            <Alert>
              <AlertDescription>{notice}</AlertDescription>
            </Alert>
          ) : null}
          <FormAlert message={message} errors={errors} />
          <input type="hidden" name="next" value={next ?? ""} />
          <FormField id="username" label="Nom d'utilisateur" errors={errors.username}>
            <Input id="username" name="username" autoComplete="username" aria-invalid={!!errors.username} />
          </FormField>
          <FormField id="password" label="Mot de passe" errors={errors.password}>
            <Input
              id="password"
              name="password"
              type="password"
              autoComplete="current-password"
              aria-invalid={!!errors.password}
            />
          </FormField>
          <Button type="submit" disabled={pending} className="w-full">
            {pending ? "Connexion…" : "Se connecter"}
          </Button>
        </form>
      </CardContent>
      <CardFooter className="justify-center text-sm text-muted-foreground">
        Pas encore de compte ?&nbsp;
        <Link href="/register" className="font-medium text-primary hover:underline">
          Créer un compte
        </Link>
      </CardFooter>
    </Card>
  );
}
