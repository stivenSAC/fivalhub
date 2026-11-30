from rest_framework import serializers

from apps.market_data.serializers import FXRateSerializer, QuoteSerializer
from apps.markets.models import Exchange, Market


class MarketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Market
        fields = [
            "id",
            "name",
            "code",
            "country_code",
            "timezone",
            "currency",
            "is_active",
        ]


class ExchangeSerializer(serializers.ModelSerializer):
    market_code = serializers.CharField(source="market.code", read_only=True)
    market_name = serializers.CharField(source="market.name", read_only=True)

    class Meta:
        model = Exchange
        fields = [
            "id",
            "name",
            "mic_code",
            "website",
            "timezone",
            "is_active",
            "market_code",
            "market_name",
        ]


class OverviewInstrumentSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    name = serializers.CharField()
    slug = serializers.SlugField()
    instrument_type = serializers.CharField()
    currency = serializers.CharField()
    ticker = serializers.CharField(allow_null=True)
    latest_quote = QuoteSerializer(allow_null=True)


class MarketOverviewSerializer(serializers.Serializer):
    markets = MarketSerializer(many=True)
    featured_instruments = OverviewInstrumentSerializer(many=True)
    fx_rates = FXRateSerializer(many=True)
