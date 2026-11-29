import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AuthProvider, useAuth } from "@/features/auth/auth-provider";
import { DensityPreview } from "@/features/markets/density-preview";
import { getDictionary } from "@/i18n/config";

function DensityToggleHarness() {
  const { densityMode, setDensityMode, themeMode, setThemeMode } = useAuth();
  return (
    <div>
      <span data-testid="density-value">{densityMode}</span>
      <span data-testid="theme-value">{themeMode}</span>
      <button type="button" onClick={() => void setDensityMode("pro")}>
        switch-pro
      </button>
      <button type="button" onClick={() => void setThemeMode("dark")}>
        switch-dark
      </button>
      <DensityPreview locale="es" dict={getDictionary("es")} />
    </div>
  );
}

describe("AuthProvider preferences and dual density preview", () => {
  beforeEach(() => {
    localStorage.clear();
    document.documentElement.classList.remove("dark");
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: false,
        status: 401,
        json: async () => ({ detail: "Unauthorized" }),
      }),
    );
  });

  it("defaults to light theme and essential density, and expands columns in pro mode", async () => {
    render(
      <AuthProvider>
        <DensityToggleHarness />
      </AuthProvider>,
    );

    expect(screen.getByTestId("density-value")).toHaveTextContent("essential");
    expect(screen.getByTestId("theme-value")).toHaveTextContent("light");
    expect(screen.queryByText("Max Drawdown")).not.toBeInTheDocument();

    fireEvent.click(screen.getByText("switch-pro"));
    await waitFor(() => {
      expect(screen.getByTestId("density-value")).toHaveTextContent("pro");
    });
    expect(screen.getByText("Max Drawdown")).toBeInTheDocument();
    expect(screen.getByText("N/D")).toBeInTheDocument();

    fireEvent.click(screen.getByText("switch-dark"));
    await waitFor(() => {
      expect(document.documentElement.classList.contains("dark")).toBe(true);
    });
  });
});
