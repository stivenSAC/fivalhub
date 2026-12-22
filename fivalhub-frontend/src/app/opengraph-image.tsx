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
            <div
              style={{
                width: "52px",
                height: "52px",
                borderRadius: "10px",
                backgroundColor: "#0F766E",
                color: "#FFFFFF",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontSize: "24px",
                fontWeight: 800,
                letterSpacing: "-0.02em",
              }}
            >
              FH
            </div>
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
