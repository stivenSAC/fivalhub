"use client";

import * as React from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { useAuth } from "@/features/auth/auth-provider";
import type { Dictionary, Locale } from "@/i18n/config";
import { extractApiErrorMessage } from "@/lib/errors";
import {
  getAcademyProgress,
  getCourseDetail,
  listCourses,
  listGlossaryTerms,
  updateLessonProgress,
  type AcademyProgressSummary,
  type CourseDetail,
  type CourseLevel,
  type CourseListItem,
  type GlossaryTerm,
} from "@/services/academy";

interface AcademyWorkspaceProps {
  locale: Locale;
  dict: Dictionary;
  initialTermSlug?: string;
}

const LEVELS: CourseLevel[] = ["BEGINNER", "INTERMEDIATE", "ADVANCED"];

export function AcademyWorkspace({
  locale,
  dict,
  initialTermSlug,
}: AcademyWorkspaceProps) {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = React.useState<"courses" | "glossary">(
    initialTermSlug ? "glossary" : "courses",
  );
  const [level, setLevel] = React.useState<CourseLevel | "">("");
  const [courses, setCourses] = React.useState<CourseListItem[]>([]);
  const [activeCourse, setActiveCourse] = React.useState<CourseDetail | null>(null);
  const [progress, setProgress] = React.useState<AcademyProgressSummary | null>(null);
  const [glossaryQuery, setGlossaryQuery] = React.useState(initialTermSlug ?? "");
  const [terms, setTerms] = React.useState<GlossaryTerm[]>([]);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    let cancelled = false;
    listCourses(level || undefined)
      .then((rows) => {
        if (!cancelled) setCourses(rows);
      })
      .catch((err) => {
        if (!cancelled) setError(extractApiErrorMessage(err, dict.academy.errorGeneric));
      });
    return () => {
      cancelled = true;
    };
  }, [level, dict.academy.errorGeneric]);

  React.useEffect(() => {
    let cancelled = false;
    listGlossaryTerms(glossaryQuery.trim() ? { q: glossaryQuery.trim() } : undefined)
      .then((rows) => {
        if (!cancelled) setTerms(rows);
      })
      .catch((err) => {
        if (!cancelled) setError(extractApiErrorMessage(err, dict.academy.errorGeneric));
      });
    return () => {
      cancelled = true;
    };
  }, [glossaryQuery, dict.academy.errorGeneric]);

  const refreshProgress = React.useCallback(async () => {
    if (!user) {
      setProgress(null);
      return;
    }
    try {
      setProgress(await getAcademyProgress());
    } catch {
      setProgress(null);
    }
  }, [user]);

  React.useEffect(() => {
    void refreshProgress();
  }, [refreshProgress]);

  const handleOpenCourse = async (slug: string) => {
    setError(null);
    try {
      setActiveCourse(await getCourseDetail(slug));
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.academy.errorGeneric));
    }
  };

  const handleToggleLesson = async (lessonId: string, currentlyCompleted: boolean) => {
    if (!user) return;
    setError(null);
    try {
      await updateLessonProgress(lessonId, !currentlyCompleted);
      await refreshProgress();
    } catch (err) {
      setError(extractApiErrorMessage(err, dict.academy.errorGeneric));
    }
  };

  const completedSet = new Set(progress?.completed_lesson_ids ?? []);
  const courseProgressBySlug = new Map(
    (progress?.courses ?? []).map((c) => [c.course_slug, c]),
  );

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[var(--foreground)]">
            {dict.academy.title}
          </h1>
          <p className="text-sm text-[var(--muted-foreground)]">{dict.academy.subtitle}</p>
        </div>

        <div className="flex items-center gap-2" role="tablist">
          <Button
            type="button"
            role="tab"
            aria-selected={activeTab === "courses"}
            size="sm"
            variant={activeTab === "courses" ? "default" : "outline"}
            onClick={() => setActiveTab("courses")}
          >
            {dict.academy.tabCourses}
          </Button>
          <Button
            type="button"
            role="tab"
            aria-selected={activeTab === "glossary"}
            size="sm"
            variant={activeTab === "glossary" ? "default" : "outline"}
            onClick={() => setActiveTab("glossary")}
          >
            {dict.academy.tabGlossary}
          </Button>
        </div>
      </div>

      {error && (
        <div
          role="alert"
          className="rounded-[6px] bg-[var(--bearish-bg)] px-3 py-2 text-xs text-[var(--bearish)]"
        >
          {error}
        </div>
      )}

      {activeTab === "courses" && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex flex-wrap gap-1.5">
              <Button
                type="button"
                size="sm"
                variant={level === "" ? "default" : "outline"}
                onClick={() => setLevel("")}
              >
                {dict.academy.allLevels}
              </Button>
              {LEVELS.map((lv) => (
                <Button
                  key={lv}
                  type="button"
                  size="sm"
                  variant={level === lv ? "default" : "outline"}
                  onClick={() => setLevel(lv)}
                >
                  {lv}
                </Button>
              ))}
            </div>
            {!user && (
              <p className="text-xs text-[var(--muted-foreground)]">
                {dict.academy.loginForProgress}
              </p>
            )}
          </div>

          {courses.length === 0 ? (
            <Card>
              <CardContent className="py-8 text-center text-sm text-[var(--muted-foreground)]">
                {dict.academy.emptyCourses}
              </CardContent>
            </Card>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {courses.map((course) => {
                const prog = courseProgressBySlug.get(course.slug);
                return (
                  <Card key={course.id}>
                    <CardHeader className="space-y-2">
                      <div className="flex items-center justify-between gap-2">
                        <Badge variant="outline">{course.level}</Badge>
                        {prog && (
                          <Badge variant="bullish" className="font-mono-num">
                            {prog.completed_lessons}/{prog.total_lessons} ({prog.progress_percent}%)
                          </Badge>
                        )}
                      </div>
                      <CardTitle className="text-base">
                        {locale === "es" ? course.title_es : course.title_en}
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-3">
                      <p className="text-xs text-[var(--muted-foreground)]">
                        {locale === "es" ? course.summary_es : course.summary_en}
                      </p>
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        onClick={() => void handleOpenCourse(course.slug)}
                      >
                        {dict.academy.openCourse} ({course.lessons_count})
                      </Button>
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          )}

          {activeCourse && (
            <Card>
              <CardHeader>
                <CardTitle>
                  {locale === "es" ? activeCourse.title_es : activeCourse.title_en}
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {activeCourse.lessons.map((lesson) => {
                  const isDone = completedSet.has(lesson.id);
                  return (
                    <div
                      key={lesson.id}
                      className="rounded-[6px] border border-[var(--border)] p-3 space-y-2"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <h3 className="text-sm font-semibold">
                          {locale === "es" ? lesson.title_es : lesson.title_en}
                        </h3>
                        {user && (
                          <Button
                            type="button"
                            size="sm"
                            variant={isDone ? "default" : "outline"}
                            onClick={() => void handleToggleLesson(lesson.id, isDone)}
                          >
                            {isDone ? dict.academy.completed : dict.academy.markCompleted}
                          </Button>
                        )}
                      </div>
                      <p className="text-xs text-[var(--muted-foreground)] leading-relaxed">
                        {locale === "es" ? lesson.content_es : lesson.content_en}
                      </p>
                    </div>
                  );
                })}
              </CardContent>
            </Card>
          )}
        </div>
      )}

      {activeTab === "glossary" && (
        <div className="space-y-4">
          <Input
            aria-label={dict.academy.searchGlossary}
            placeholder={dict.academy.searchGlossary}
            value={glossaryQuery}
            onChange={(e) => setGlossaryQuery(e.target.value)}
            className="max-w-md"
          />

          {terms.length === 0 ? (
            <Card>
              <CardContent className="py-8 text-center text-sm text-[var(--muted-foreground)]">
                {dict.academy.emptyGlossary}
              </CardContent>
            </Card>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {terms.map((term) => (
                <Card
                  key={term.id}
                  className={
                    initialTermSlug === term.slug ? "border-[var(--primary)]" : undefined
                  }
                >
                  <CardHeader className="flex flex-row items-center justify-between gap-2">
                    <CardTitle className="text-base">
                      {locale === "es" ? term.term_es : term.term_en}
                    </CardTitle>
                    <Badge variant="outline">{term.category}</Badge>
                  </CardHeader>
                  <CardContent className="space-y-2 text-xs">
                    <p className="font-medium text-[var(--foreground)]">
                      {locale === "es" ? term.short_definition_es : term.short_definition_en}
                    </p>
                    {(locale === "es" ? term.full_explanation_es : term.full_explanation_en) && (
                      <p className="text-[var(--muted-foreground)] leading-relaxed">
                        {locale === "es" ? term.full_explanation_es : term.full_explanation_en}
                      </p>
                    )}
                  </CardContent>
                </Card>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
