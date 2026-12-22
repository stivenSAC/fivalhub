import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "FivalHub — Centro Financiero Integral",
    short_name: "FivalHub",
    description:
      "Mercados globales, 35 calculadoras financieras deterministas con precisión Decimal, economía macro y gestión de portafolios.",
    start_url: "/es",
    display: "standalone",
    background_color: "#F8FAFC",
    theme_color: "#0F766E",
    icons: [
      {
        src: "/icon.svg",
        sizes: "any",
        type: "image/svg+xml",
      },
      {
        src: "/icon",
        sizes: "96x96",
        type: "image/png",
      },
      {
        src: "/icons/icon-192.png",
        sizes: "192x192",
        type: "image/png",
      },
      {
        src: "/icons/icon-512.png",
        sizes: "512x512",
        type: "image/png",
        purpose: "any",
      },
    ],
  };
}
