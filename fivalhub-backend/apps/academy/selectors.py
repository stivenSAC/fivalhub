from django.db.models import Count, Q, QuerySet

from apps.academy.models import Course, GlossaryTerm, UserLessonProgress


def list_published_courses(*, level: str | None = None) -> QuerySet[Course]:
    qs = (
        Course.objects.filter(is_published=True)
        .annotate(lessons_count=Count("lessons", distinct=True))
    )
    if level:
        qs = qs.filter(level=level.upper())
    return qs.order_by("order", "title_en")


def get_published_course_by_slug(*, slug: str) -> Course | None:
    return (
        Course.objects.filter(slug=slug, is_published=True)
        .prefetch_related("lessons")
        .first()
    )


def list_glossary_terms(
    *,
    query: str | None = None,
    category: str | None = None,
) -> QuerySet[GlossaryTerm]:
    qs = GlossaryTerm.objects.filter(is_published=True)
    if category:
        qs = qs.filter(category=category.upper())
    if query:
        qs = qs.filter(
            Q(term_es__icontains=query)
            | Q(term_en__icontains=query)
            | Q(short_definition_es__icontains=query)
            | Q(short_definition_en__icontains=query)
            | Q(slug__icontains=query)
        )
    return qs.order_by("term_en")


def get_glossary_term_by_slug(*, slug: str) -> GlossaryTerm | None:
    return GlossaryTerm.objects.filter(slug=slug, is_published=True).first()


def list_user_progress(*, user) -> QuerySet[UserLessonProgress]:
    return (
        UserLessonProgress.objects.filter(user=user)
        .select_related("lesson", "lesson__course")
        .order_by("-updated_at")
    )
