from rest_framework import serializers

from apps.news.models import NewsArticle, NewsSource


class NewsSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewsSource
        fields = [
            "id",
            "name",
            "code",
            "website",
            "license_type",
            "attribution_required",
            "status",
        ]
        read_only_fields = fields


class RelatedInstrumentSummarySerializer(serializers.Serializer):
    id = serializers.UUIDField()
    name = serializers.CharField()
    slug = serializers.CharField()


class NewsArticleSerializer(serializers.ModelSerializer):
    source_name = serializers.SerializerMethodField()
    source_code = serializers.SerializerMethodField()
    source_website = serializers.SerializerMethodField()
    license_type = serializers.SerializerMethodField()
    attribution_required = serializers.SerializerMethodField()
    related_instruments = RelatedInstrumentSummarySerializer(many=True, read_only=True)

    class Meta:
        model = NewsArticle
        fields = [
            "id",
            "title",
            "summary",
            "original_url",
            "published_at",
            "language",
            "category",
            "source_name",
            "source_code",
            "source_website",
            "license_type",
            "attribution_required",
            "related_instruments",
        ]
        read_only_fields = fields

    def get_source_name(self, obj: NewsArticle) -> str:
        return obj.source.name

    def get_source_code(self, obj: NewsArticle) -> str:
        return obj.source.code

    def get_source_website(self, obj: NewsArticle) -> str:
        return obj.source.website

    def get_license_type(self, obj: NewsArticle) -> str:
        return obj.source.license_type

    def get_attribution_required(self, obj: NewsArticle) -> bool:
        return obj.source.attribution_required
