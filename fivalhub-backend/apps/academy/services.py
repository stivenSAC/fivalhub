from decimal import ROUND_HALF_UP, Decimal

from django.db import transaction
from django.utils import timezone

from apps.academy.models import Course, Lesson, UserLessonProgress

PCT_QUANT = Decimal("0.01")


@transaction.atomic
def upsert_lesson_progress(
    *,
    user,
    lesson: Lesson,
    is_completed: bool,
) -> UserLessonProgress:
    progress, _ = UserLessonProgress.objects.update_or_create(
        user=user,
        lesson=lesson,
        defaults={
            "is_completed": is_completed,
            "completed_at": timezone.now() if is_completed else None,
        },
    )
    return progress


def get_user_academy_progress_summary(*, user) -> dict:
    completed_lesson_ids = list(
        UserLessonProgress.objects.filter(user=user, is_completed=True).values_list(
            "lesson_id", flat=True
        )
    )
    completed_set = set(completed_lesson_ids)

    courses = Course.objects.filter(is_published=True).prefetch_related("lessons").order_by("order")
    course_summaries = []
    for course in courses:
        lessons = list(course.lessons.all())
        total = len(lessons)
        done = sum(1 for lesson in lessons if lesson.id in completed_set)
        pct = (
            ((Decimal(done) / Decimal(total)) * Decimal("100")).quantize(
                PCT_QUANT, rounding=ROUND_HALF_UP
            )
            if total > 0
            else Decimal("0.00")
        )
        course_summaries.append(
            {
                "course_id": str(course.id),
                "course_slug": course.slug,
                "completed_lessons": done,
                "total_lessons": total,
                "progress_percent": pct,
            }
        )

    return {
        "completed_lesson_ids": [str(lid) for lid in completed_lesson_ids],
        "courses": course_summaries,
    }
