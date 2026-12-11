import type { Metadata } from "next";

import { LoginForm } from "./login-form";

export const metadata: Metadata = { title: "Connexion" };

const REASONS: Record<string, string> = {
  expired: "Votre session a expiré. Veuillez vous reconnecter.",
  logout: "Vous êtes déconnecté.",
};

export default async function LoginPage({ searchParams }: { searchParams: Promise<{ next?: string; reason?: string }> }) {
  const { next, reason } = await searchParams;
  return <LoginForm next={next} notice={reason ? REASONS[reason] : undefined} />;
}
