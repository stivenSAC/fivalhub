import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { GlossaryTooltip } from "@/components/ui/glossary-tooltip";
import { AcademyWorkspace } from "@/features/academy/academy-workspace";
import { AuthProvider } from "@/features/auth/auth-provider";
import { getDictionary } from "@/i18n/config";

describe("Phase 6E Financial Academy & Glossary Tooltip UI", () => {
  const dict = getDictionary("es");

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("opens a course, marks a lesson completed, and searches glossary terms", async () => {
    const completed: string[] = [];
    const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      const method = init?.method ?? "GET";

      if (url.includes("/users/me/")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            id: "u1",
            email: "elena@example.com",
            first_name: "Elena",
            last_name: "Learner",
            is_verified: true,
            profile: { bio: "", country: "US", phone_number: "" },
            preference: {
              preferred_language: "es",
              base_currency: "USD",
              theme_mode: "light",
              display_density: "essential",
            },
          }),
        };
      }
      if (url.includes("/academy/courses/investing-101/")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            id: "c1",
            slug: "investing-101",
            title_es: "Inversión 101",
            title_en: "Investing 101",
            summary_es: "Fundamentos.",
            summary_en: "Fundamentals.",
            level: "BEGINNER",
            estimated_minutes: 20,
            order: 1,
            lessons: [
              {
                id: "l1",
                slug: "compound-interest",
                title_es: "Interés compuesto",
                title_en: "Compound interest",
                content_es: "Explicación del interés compuesto.",
                content_en: "Compound interest explanation.",
                order: 1,
                estimated_minutes: 5,
              },
            ],
          }),
        };
      }
      if (url.includes("/academy/courses/")) {
        return {
          ok: true,
          status: 200,
          json: async () => [
            {
              id: "c1",
              slug: "investing-101",
              title_es: "Inversión 101",
              title_en: "Investing 101",
              summary_es: "Fundamentos.",
              summary_en: "Fundamentals.",
              level: "BEGINNER",
              estimated_minutes: 20,
              order: 1,
              lessons_count: 1,
            },
          ],
        };
      }
      if (url.includes("/academy/progress/") && method === "POST") {
        completed.push("l1");
        return {
          ok: true,
          status: 200,
          json: async () => ({
            id: "p1",
            lesson_id: "l1",
            course_slug: "investing-101",
            is_completed: true,
            completed_at: "2026-12-03T00:00:00Z",
            updated_at: "2026-12-03T00:00:00Z",
          }),
        };
      }
      if (url.includes("/academy/progress/")) {
        return {
          ok: true,
          status: 200,
          json: async () => ({
            completed_lesson_ids: completed,
            courses: [
              {
                course_id: "c1",
                course_slug: "investing-101",
                completed_lessons: completed.length,
                total_lessons: 1,
                progress_percent: completed.length ? "100.00" : "0.00",
              },
            ],
          }),
        };
      }
      if (url.includes("/academy/glossary/")) {
        return {
          ok: true,
          status: 200,
          json: async () => [
            {
              id: "g1",
              slug: "pe-ratio",
              term_es: "Ratio PER",
              term_en: "P/E Ratio",
              short_definition_es: "Relación precio/beneficio.",
              short_definition_en: "Price-to-earnings ratio.",
              full_explanation_es: "",
              full_explanation_en: "",
              category: "VALUATION",
            },
          ],
        };
      }
      return { ok: true, status: 200, json: async () => [] };
    });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <AuthProvider>
        <AcademyWorkspace locale="es" dict={dict} />
      </AuthProvider>,
    );

    expect(await screen.findByText("Inversión 101")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: new RegExp(dict.academy.openCourse) }));
    expect(await screen.findByText("Interés compuesto")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: dict.academy.markCompleted }));
    expect(await screen.findByRole("button", { name: dict.academy.completed })).toBeInTheDocument();

    fireEvent.click(screen.getByRole("tab", { name: dict.academy.tabGlossary }));
    expect(await screen.findByText("Ratio PER")).toBeInTheDocument();
  });

  it("GlossaryTooltip fetches definition in Essential mode and links to academy glossary", async () => {
    const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input);
      if (url.includes("/users/me/")) {
        return { ok: false, status: 401, json: async () => ({}) };
      }
      return {
        ok: true,
        status: 200,
        json: async () => ({
          id: "g1",
          slug: "pe-ratio",
          term_es: "Ratio PER",
          term_en: "P/E Ratio",
          short_definition_es: "Relación precio/beneficio.",
          short_definition_en: "Price-to-earnings ratio.",
          full_explanation_es: "",
          full_explanation_en: "",
          category: "VALUATION",
        }),
      };
    });
    vi.stubGlobal("fetch", fetchMock);

    render(
      <AuthProvider>
        <GlossaryTooltip slug="pe-ratio" locale="es" />
      </AuthProvider>,
    );

    fireEvent.click(screen.getByRole("button", { name: "pe-ratio" }));
    expect(await screen.findByRole("tooltip")).toHaveTextContent("Relación precio/beneficio.");
    expect(screen.getByRole("link", { name: "Ver en glosario" })).toHaveAttribute(
      "href",
      "/es/academy?term=pe-ratio",
    );
  });
});
