from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.news import selectors
from apps.news.models import NewsArticle
from apps.news.serializers import NewsArticleSerializer, NewsSourceSerializer


class NewsArticleListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["News"],
        summary="Listar noticias financieras con fuente original, licencia y atribución",
        parameters=[
            OpenApiParameter(name="language", type=str, required=False, description="es o en"),
            OpenApiParameter(
                name="category",
                type=str,
                required=False,
                enum=[c for c, _ in NewsArticle.Category.choices],
            ),
            OpenApiParameter(name="instrument", type=str, required=False, description="Slug del instrumento"),
            OpenApiParameter(name="source", type=str, required=False, description="Código de la fuente"),
            OpenApiParameter(name="q", type=str, required=False),
        ],
        responses={200: NewsArticleSerializer(many=True)},
    )
    def get(self, request):
        language = request.query_params.get("language")
        category = request.query_params.get("category")
        instrument_slug = request.query_params.get("instrument")
        source_code = request.query_params.get("source")
        query = request.query_params.get("q")

        if category and category.upper() not in NewsArticle.Category.values:
            return Response(
                {
                    "error": {
                        "code": "INVALID_CATEGORY",
                        "message": "Invalid news category filter.",
                        "details": {},
                    }
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        qs = selectors.list_news_articles(
            language=language,
            category=category,
            instrument_slug=instrument_slug,
            source_code=source_code,
            query=query,
        )
        return Response(NewsArticleSerializer(qs, many=True).data, status=status.HTTP_200_OK)


class NewsSourceListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        tags=["News"],
        summary="Listar fuentes de noticias activas y su tipo de licencia",
        responses={200: NewsSourceSerializer(many=True)},
    )
    def get(self, request):
        qs = selectors.list_active_news_sources()
        return Response(NewsSourceSerializer(qs, many=True).data, status=status.HTTP_200_OK)
