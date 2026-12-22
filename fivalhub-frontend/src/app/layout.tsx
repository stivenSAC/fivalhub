import type { Metadata } from "next";
import { JetBrains_Mono, Plus_Jakarta_Sans } from "next/font/google";
import "./globals.css";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL ?? "https://fivalhub.io";

const plusJakarta = Plus_Jakarta_Sans({
  subsets: ["latin"],
  variable: "--font-sans",
  display: "swap",
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  display: "swap",
});

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: "FivalHub — Centro financiero integral, bilingüe y determinista",
    template: "%s",
  },
  description:
    "Cotizaciones globales de acciones, ETFs, criptomonedas, divisas y materias primas; 35 calculadoras financieras exactas y gestión de portafolios.",
  applicationName: "FivalHub",
  openGraph: {
    type: "website",
    siteName: "FivalHub",
    url: SITE_URL,
  },
  twitter: {
    card: "summary_large_image",
    title: "FivalHub",
    description:
      "Global markets, 35 deterministic Decimal financial calculators, macro economy, and portfolios.",
  },
};

const organizationJsonLd = {
  "@context": "https://schema.org",
  "@type": "Organization",
  name: "FivalHub",
  url: SITE_URL,
  logo: `${SITE_URL}/icon`,
  description:
    "Bilingual deterministic financial hub for global markets, 35 Decimal financial calculators, macro economy, and personal finance.",
  sameAs: ["https://github.com/stivenSAC/fivalhub"],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="es"
      suppressHydrationWarning
      className={`${plusJakarta.variable} ${jetbrainsMono.variable}`}
    >
      <body>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(organizationJsonLd) }}
        />
        {children}
      </body>
    </html>
  );
}
