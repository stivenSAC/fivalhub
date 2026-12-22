import { ImageResponse } from "next/og";

export const alt = "FivalHub — Global Markets & 35 Deterministic Financial Calculators";
export const size = {
  width: 1200,
  height: 630,
};
export const contentType = "image/png";

export default function OpenGraphImage() {
  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          backgroundColor: "#F8FAFC",
          padding: "64px 72px",
          fontFamily: "system-ui, -apple-system, sans-serif",
          borderTop: "10px solid #0F766E",
        }}
      >
        {/* Top brand bar */}
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "16px" }}>
            <svg
              xmlns="http://www.w3.org/2000/svg"
              viewBox="0 0 64 64"
              width="56"
              height="56"
              fill="none"
            >
              <rect width="64" height="64" rx="14" fill="#0F766E" />
              <path d="M12 13H28V18H17.5V22.5H26.5V27.5H17.5V37H12V13Z" fill="#FFFFFF" />
              <path
                d="M31.5 13H37V22.5H43V13H48.5V32.5L43 37V27.5H37V37H31.5V13Z"
                fill="#FFFFFF"
              />
              <path
                d="M12 49.5C26 50.5 40 46 51.5 35.5"
                stroke="#FFFFFF"
                strokeWidth="2.8"
                strokeLinecap="round"
              />
              <circle cx="52.5" cy="34.5" r="3.4" fill="#99F6E4" />
            </svg>
            <span
              style={{
                fontSize: "30px",
                fontWeight: 800,
                color: "#0F172A",
                letterSpacing: "-0.02em",
              }}
            >
              FivalHub
            </span>
          </div>

          <div
            style={{
              display: "flex",
              alignItems: "center",
              borderRadius: "8px",
              border: "1px solid #CBD5E1",
              backgroundColor: "#FFFFFF",
              padding: "10px 18px",
              fontSize: "18px",
              fontWeight: 600,
              color: "#0F766E",
            }}
          >
            fivalhub.io · ES / EN
          </div>
        </div>

        {/* Center editorial headline */}
        <div style={{ display: "flex", flexDirection: "column", gap: "18px", maxWidth: "960px" }}>
          <div
            style={{
              fontSize: "54px",
              fontWeight: 800,
              color: "#0F172A",
              lineHeight: 1.12,
              letterSpacing: "-0.03em",
            }}
          >
            Centro financiero integral, bilingüe y determinista
          </div>
          <div
            style={{
              fontSize: "24px",
              color: "#475569",
              lineHeight: 1.4,
            }}
          >
            Global Markets · 35 Decimal Financial Calculators · Macro Economy · Portfolios
          </div>
        </div>

        {/* Bottom verified metrics strip */}
        <div style={{ display: "flex", gap: "20px" }}>
          {[
            { value: "470+", label: "Global Assets & FX" },
            { value: "35", label: "Decimal Calculators" },
            { value: "100%", label: "Exact Decimal Engine" },
          ].map((stat) => (
            <div
              key={stat.label}
              style={{
                display: "flex",
                flexDirection: "column",
                backgroundColor: "#FFFFFF",
                border: "1px solid #E2E8F0",
                borderRadius: "10px",
                padding: "18px 26px",
                minWidth: "240px",
              }}
            >
              <span style={{ fontSize: "30px", fontWeight: 800, color: "#0F766E" }}>
                {stat.value}
              </span>
              <span style={{ fontSize: "16px", color: "#64748B", marginTop: "4px" }}>
                {stat.label}
              </span>
            </div>
          ))}
        </div>
      </div>
    ),
    { ...size },
  );
}
