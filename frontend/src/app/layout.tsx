import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: { default: "TravelHub", template: "%s · TravelHub" },
  description: "Planifiez et gérez vos voyages, destinations et activités.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="fr-CA">
      <body className="min-h-screen font-sans">{children}</body>
    </html>
  );
}
