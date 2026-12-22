"use client";

import * as React from "react";

interface GlobalErrorProps {
  error: Error & { digest?: string };
  reset: () => void;
}

export default function GlobalError({ error, reset }: GlobalErrorProps) {
  React.useEffect(() => {
    console.error("FivalHub global error boundary:", error);
  }, [error]);

  return (
    <html lang="es">
      <body
        style={{
          margin: 0,
          minHeight: "100vh",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          backgroundColor: "#F8FAFC",
          color: "#0F172A",
          fontFamily: "system-ui, -apple-system, sans-serif",
          padding: "24px",
        }}
      >
        <main
          style={{
            width: "100%",
            maxWidth: "500px",
            backgroundColor: "#FFFFFF",
            border: "1px solid #E2E8F0",
            borderRadius: "8px",
            padding: "32px",
          }}
        >
          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              marginBottom: "16px",
            }}
          >
            <strong style={{ fontSize: "16px", color: "#0F766E" }}>FivalHub</strong>
            <span
              style={{
                fontSize: "12px",
                fontFamily: "monospace",
                border: "1px solid #CBD5E1",
                borderRadius: "6px",
                padding: "2px 8px",
                color: "#475569",
              }}
            >
              HTTP 500
            </span>
          </div>
          <h1 style={{ fontSize: "20px", margin: "0 0 10px 0" }}>
            Error inesperado · Unexpected error
          </h1>
          <p style={{ fontSize: "14px", color: "#475569", lineHeight: 1.5, margin: "0 0 20px 0" }}>
            No pudimos cargar la aplicación en este momento. Intenta recargar o volver al inicio.
          </p>
          <div style={{ display: "flex", gap: "10px", flexWrap: "wrap" }}>
            <button
              type="button"
              onClick={() => reset()}
              style={{
                backgroundColor: "#0F766E",
                color: "#FFFFFF",
                border: "none",
                borderRadius: "6px",
                padding: "9px 16px",
                fontSize: "13px",
                fontWeight: 600,
                cursor: "pointer",
              }}
            >
              Reintentar / Reload
            </button>
            <button
              type="button"
              onClick={() => {
                window.location.href = "/es";
              }}
              style={{
                backgroundColor: "#FFFFFF",
                color: "#0F172A",
                border: "1px solid #CBD5E1",
                borderRadius: "6px",
                padding: "9px 16px",
                fontSize: "13px",
                fontWeight: 600,
                cursor: "pointer",
              }}
            >
              Ir a FivalHub
            </button>
          </div>
        </main>
      </body>
    </html>
  );
}
