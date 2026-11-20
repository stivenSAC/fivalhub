import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "FivalHub",
  description: "Centro financiero integral, bilingüe y determinista",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="es" suppressHydrationWarning>
      <body>{children}</body>
    </html>
  );
}
