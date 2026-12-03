import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { CalendarWorkspace } from "@/features/calendar/calendar-workspace";
import { getDictionary } from "@/i18n/config";

describe("Phase 6C Economic Calendar UI", () => {
  const dict = getDictionary("es");

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("renders events adapted to timezone and refetches when timezone changes", async () => {
    const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      const isMadrid = url.includes("Europe%2FMadrid");
      return {
        ok: true,
        status: 200,
        json: async () => [
          {
            id: "ev-1",
            country_code: "US",
            title: "FOMC Minutes Release",
            category: "CENTRAL_BANK",
            importance: "HIGH",
            scheduled_at: "2026-12-03T01:30:00Z",
            scheduled_at_local: isMadrid
              ? "2026-12-03T02:30:00+01:00"
              : "2026-12-02T20:30:00-05:00",
            timezone: isMadrid ? "Europe/Madrid" : "America/Bogota",
            previous_value: "4.75%",
            consensus_value: "4.50%",
            actual_value: "",
            currency: "USD",
            source_name: "MacroCal",
            source_code: "macrocal",
            instrument_slug: null,
          },
        ],
      };
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<CalendarWorkspace locale="es" dict={dict} />);

    expect(await screen.findByText("FOMC Minutes Release")).toBeInTheDocument();
    expect(screen.getAllByText("HIGH").length).toBeGreaterThanOrEqual(2);
    expect(screen.getByText("4.50%")).toBeInTheDocument();

    fireEvent.change(screen.getByLabelText(dict.calendar.timezoneLabel), {
      target: { value: "Europe/Madrid" },
    });
    expect(await screen.findByText("2026-12-03 02:30")).toBeInTheDocument();
  });
});
