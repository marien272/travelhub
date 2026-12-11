import Link from "next/link";
import { Plane } from "lucide-react";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center gap-6 bg-gradient-to-b from-sky-50 to-background px-4 py-10">
      <Link href="/" className="flex items-center gap-2 text-xl font-bold text-primary">
        <Plane className="size-6" /> TravelHub
      </Link>
      <div className="w-full max-w-md">{children}</div>
    </main>
  );
}
