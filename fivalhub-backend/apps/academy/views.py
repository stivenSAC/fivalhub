from django.http import Http404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.academy import selectors, services
from apps.academy.models import Course
from apps.academy.serializers import (
    AcademyProgressSummarySerializer,
    CourseDetailSerializer,
    CourseListSerializer,
    GlossaryTermSerializer,
    LessonProgressUpdateSerializer,
    UserLessonProgressSerializer,
)


class CourseListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Academy"],
        summary="Listar cursos publicados de la Academia Financiera",
        parameters=[
            OpenApiParameter(
                name="level",
                type=str,
                required=False,
                enum=[c for c, _ in Course.Level.choices],
            )
        ],
        responses={200: CourseListSerializer(many=True)},
    )
    def get(self, request):
        level = request.query_params.get("level")
        if level and level.upper() not in Course.Level.values:
            return Response(
                {
                    "error": {
                        "code": "INVALID_LEVEL",
                        "message": "Invalid course level filter.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        qs = selectors.list_published_courses(level=level)
        return Response(CourseListSerializer(qs, many=True).data, status=status.HTTP_200_OK)


class CourseDetailView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Academy"],
        summary="Consultar curso y sus lecciones por slug",
        responses={200: CourseDetailSerializer},
    )
    def get(self, request, slug: str):
        course = selectors.get_published_course_by_slug(slug=slug)
        if course is None:
            raise Http404
        return Response(CourseDetailSerializer(course).data, status=status.HTTP_200_OK)


class GlossaryTermListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Academy"],
        summary="Listar términos del glosario financiero interactivo",
        parameters=[
            OpenApiParameter(name="q", type=str, required=False),
            OpenApiParameter(name="category", type=str, required=False),
        ],
        responses={200: GlossaryTermSerializer(many=True)},
    )
    def get(self, request):
        qs = selectors.list_glossary_terms(
            query=request.query_params.get("q"),
            category=request.query_params.get("category"),
        )
        return Response(GlossaryTermSerializer(qs, many=True).data, status=status.HTTP_200_OK)


class GlossaryTermDetailView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["Academy"],
        summary="Consultar definición de un término del glosario por slug (para tooltips Modo Esencial)",
        responses={200: GlossaryTermSerializer},
    )
    def get(self, request, slug: str):
        term = selectors.get_glossary_term_by_slug(slug=slug)
        if term is None:
            raise Http404
        return Response(GlossaryTermSerializer(term).data, status=status.HTTP_200_OK)


class AcademyProgressView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=["Academy"],
        summary="Consultar progreso del usuario autenticado en los cursos",
        responses={200: AcademyProgressSummarySerializer},
    )
    def get(self, request):
        summary = services.get_user_academy_progress_summary(user=request.user)
        return Response(
            AcademyProgressSummarySerializer(summary).data,
            status=status.HTTP_200_OK,
        )

    @extend_schema(
        tags=["Academy"],
        summary="Marcar lección como completada o pendiente para el usuario autenticado",
        request=LessonProgressUpdateSerializer,
        responses={200: UserLessonProgressSerializer},
    )
    def post(self, request):
        serializer = LessonProgressUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        progress = services.upsert_lesson_progress(
            user=request.user,
            **serializer.validated_data,
        )
        return Response(
            UserLessonProgressSerializer(progress).data,
            status=status.HTTP_200_OK,
        )
