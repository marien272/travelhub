import Link from "next/link";
import { LogOut, Plane } from "lucide-react";

import { logout } from "@/actions/auth";
import { Button } from "@/components/ui/button";
import type { User } from "@/types/travelhub";

import { NavLinks } from "./nav-links";

export function SiteHeader({ user }: { user: User }) {
  return (
    <header className="sticky top-0 z-40 border-b bg-card/90 backdrop-blur">
      <div className="mx-auto flex max-w-6xl flex-col gap-2 px-4 py-3 md:flex-row md:items-center md:gap-6">
        <div className="flex items-center justify-between gap-4">
          <Link href="/dashboard" className="flex items-center gap-2 font-bold text-primary">
            <Plane className="size-5" /> TravelHub
          </Link>
          <form action={logout} className="md:hidden">
            <Button type="submit" variant="ghost" size="sm">
              <LogOut /> Déconnexion
            </Button>
          </form>
        </div>
        <NavLinks />
        <div className="ml-auto hidden items-center gap-3 md:flex">
          <span className="text-sm text-muted-foreground">
            {user.first_name || user.username}
          </span>
          <form action={logout}>
            <Button type="submit" variant="outline" size="sm">
              <LogOut /> Déconnexion
            </Button>
          </form>
        </div>
      </div>
    </header>
  );
}
