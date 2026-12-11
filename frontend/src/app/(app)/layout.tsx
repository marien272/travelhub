import { SiteHeader } from "@/components/layout/site-header";
import { getMe } from "@/lib/api/rest";

export default async function AppLayout({ children }: { children: React.ReactNode }) {
  const user = await getMe();
  return (
    <>
      <SiteHeader user={user} />
      <main className="mx-auto w-full max-w-6xl px-4 py-8">{children}</main>
    </>
  );
}
