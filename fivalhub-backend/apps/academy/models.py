import uuid

from django.conf import settings
from django.db import models


class Course(models.Model):
    class Level(models.TextChoices):
        BEGINNER = "BEGINNER", "Beginner"
        INTERMEDIATE = "INTERMEDIATE", "Intermediate"
        ADVANCED = "ADVANCED", "Advanced"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=140, unique=True)
    title_es = models.CharField(max_length=160)
    title_en = models.CharField(max_length=160)
    summary_es = models.TextField(blank=True, default="")
    summary_en = models.TextField(blank=True, default="")
    level = models.CharField(
        max_length=16,
        choices=Level.choices,
        default=Level.BEGINNER,
        db_index=True,
    )
    estimated_minutes = models.PositiveIntegerField(default=15)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "title_en"]

    def __str__(self) -> str:
        return f"{self.title_en} ({self.level})"


class Lesson(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="lessons",
    )
    slug = models.SlugField(max_length=140)
    title_es = models.CharField(max_length=180)
    title_en = models.CharField(max_length=180)
    content_es = models.TextField()
    content_en = models.TextField()
    order = models.PositiveIntegerField(default=0)
    estimated_minutes = models.PositiveIntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "title_en"]
        constraints = [
            models.UniqueConstraint(
                fields=["course", "slug"],
                name="academy_lesson_unique_course_slug",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.course.slug}/{self.slug}"


class UserLessonProgress(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lesson_progress",
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="user_progress",
    )
    is_completed = models.BooleanField(default=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "lesson"],
                name="academy_progress_unique_user_lesson",
            ),
        ]
        indexes = [
            models.Index(
                fields=["user", "is_completed"],
                name="academy_prog_user_comp_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.user_id} :: {self.lesson_id} ({self.is_completed})"


class GlossaryTerm(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(max_length=140, unique=True)
    term_es = models.CharField(max_length=120)
    term_en = models.CharField(max_length=120)
    short_definition_es = models.CharField(max_length=280)
    short_definition_en = models.CharField(max_length=280)
    full_explanation_es = models.TextField(blank=True, default="")
    full_explanation_en = models.TextField(blank=True, default="")
    category = models.CharField(max_length=40, default="GENERAL", db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["term_en"]

    def __str__(self) -> str:
        return f"{self.term_en} ({self.slug})"
