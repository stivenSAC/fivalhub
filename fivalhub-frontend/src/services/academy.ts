import { apiFetch } from "@/lib/api-client";
import type { components } from "@/types/api";

export type CourseListItem = components["schemas"]["CourseList"];
export type CourseDetail = components["schemas"]["CourseDetail"];
export type CourseLevel = components["schemas"]["LevelEnum"];
export type GlossaryTerm = components["schemas"]["GlossaryTerm"];
export type AcademyProgressSummary = components["schemas"]["AcademyProgressSummary"];
export type UserLessonProgress = components["schemas"]["UserLessonProgress"];

export function listCourses(level?: CourseLevel): Promise<CourseListItem[]> {
  const qs = level ? `?level=${encodeURIComponent(level)}` : "";
  return apiFetch<CourseListItem[]>(`/academy/courses/${qs}`, { method: "GET" });
}

export function getCourseDetail(slug: string): Promise<CourseDetail> {
  return apiFetch<CourseDetail>(`/academy/courses/${encodeURIComponent(slug)}/`, {
    method: "GET",
  });
}

export function listGlossaryTerms(params?: {
  q?: string;
  category?: string;
}): Promise<GlossaryTerm[]> {
  const sp = new URLSearchParams();
  if (params?.q) sp.set("q", params.q);
  if (params?.category) sp.set("category", params.category);
  const qs = sp.toString() ? `?${sp.toString()}` : "";
  return apiFetch<GlossaryTerm[]>(`/academy/glossary/${qs}`, { method: "GET" });
}

export function getGlossaryTerm(slug: string): Promise<GlossaryTerm> {
  return apiFetch<GlossaryTerm>(`/academy/glossary/${encodeURIComponent(slug)}/`, {
    method: "GET",
  });
}

export function getAcademyProgress(): Promise<AcademyProgressSummary> {
  return apiFetch<AcademyProgressSummary>("/academy/progress/", { method: "GET" });
}

export function updateLessonProgress(
  lessonId: string,
  isCompleted: boolean,
): Promise<UserLessonProgress> {
  return apiFetch<UserLessonProgress>("/academy/progress/", {
    method: "POST",
    body: JSON.stringify({ lesson_id: lessonId, is_completed: isCompleted }),
  });
}
