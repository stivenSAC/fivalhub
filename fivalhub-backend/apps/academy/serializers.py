from rest_framework import serializers

from apps.academy.models import Course, GlossaryTerm, Lesson, UserLessonProgress


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = [
            "id",
            "slug",
            "title_es",
            "title_en",
            "content_es",
            "content_en",
            "order",
            "estimated_minutes",
        ]
        read_only_fields = fields


class CourseListSerializer(serializers.ModelSerializer):
    lessons_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Course
        fields = [
            "id",
            "slug",
            "title_es",
            "title_en",
            "summary_es",
            "summary_en",
            "level",
            "estimated_minutes",
            "order",
            "lessons_count",
        ]
        read_only_fields = fields


class CourseDetailSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = [
            "id",
            "slug",
            "title_es",
            "title_en",
            "summary_es",
            "summary_en",
            "level",
            "estimated_minutes",
            "order",
            "lessons",
        ]
        read_only_fields = fields


class GlossaryTermSerializer(serializers.ModelSerializer):
    class Meta:
        model = GlossaryTerm
        fields = [
            "id",
            "slug",
            "term_es",
            "term_en",
            "short_definition_es",
            "short_definition_en",
            "full_explanation_es",
            "full_explanation_en",
            "category",
        ]
        read_only_fields = fields


class LessonProgressUpdateSerializer(serializers.Serializer):
    lesson_id = serializers.UUIDField()
    is_completed = serializers.BooleanField(default=True)

    def validate(self, attrs):
        lesson = Lesson.objects.filter(
            id=attrs.pop("lesson_id"), course__is_published=True
        ).first()
        if lesson is None:
            raise serializers.ValidationError({"lesson_id": "Lesson not found."})
        attrs["lesson"] = lesson
        return attrs


class UserLessonProgressSerializer(serializers.ModelSerializer):
    lesson_id = serializers.UUIDField(read_only=True)
    course_slug = serializers.SerializerMethodField()

    class Meta:
        model = UserLessonProgress
        fields = [
            "id",
            "lesson_id",
            "course_slug",
            "is_completed",
            "completed_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_course_slug(self, obj: UserLessonProgress) -> str:
        return obj.lesson.course.slug


class CourseProgressItemSerializer(serializers.Serializer):
    course_id = serializers.UUIDField()
    course_slug = serializers.SlugField()
    completed_lessons = serializers.IntegerField()
    total_lessons = serializers.IntegerField()
    progress_percent = serializers.DecimalField(
        max_digits=6, decimal_places=2, coerce_to_string=True
    )


class AcademyProgressSummarySerializer(serializers.Serializer):
    completed_lesson_ids = serializers.ListField(child=serializers.UUIDField())
    courses = CourseProgressItemSerializer(many=True)
