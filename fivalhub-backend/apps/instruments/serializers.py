from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.instruments.models import Instrument, InstrumentIdentifier
from apps.market_data.selectors import get_latest_quote_for_instrument
from apps.market_data.serializers import QuoteSerializer


class InstrumentIdentifierSerializer(serializers.ModelSerializer):
    exchange_mic = serializers.CharField(
        source="exchange.mic_code",
        read_only=True,
        allow_null=True,
    )
    provider_code = serializers.CharField(
        source="provider.code",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = InstrumentIdentifier
        fields = [
            "id",
            "identifier_type",
            "identifier_value",
            "exchange_mic",
            "provider_code",
        ]


class InstrumentListSerializer(serializers.ModelSerializer):
    ticker = serializers.SerializerMethodField()
    exchange_mic = serializers.SerializerMethodField()

    class Meta:
        model = Instrument
        fields = [
            "id",
            "instrument_type",
            "name",
            "slug",
            "country_code",
            "currency",
            "status",
            "ticker",
            "exchange_mic",
        ]

    def _primary_ticker(self, obj: Instrument) -> InstrumentIdentifier | None:
        return next(
            (
                ident
                for ident in obj.identifiers.all()
                if ident.identifier_type == InstrumentIdentifier.IdentifierType.TICKER
            ),
            None,
        )

    def get_ticker(self, obj: Instrument) -> str | None:
        ident = self._primary_ticker(obj)
        return ident.identifier_value if ident else None

    def get_exchange_mic(self, obj: Instrument) -> str | None:
        ident = self._primary_ticker(obj)
        return ident.exchange.mic_code if (ident and ident.exchange) else None


class InstrumentDetailSerializer(serializers.ModelSerializer):
    identifiers = InstrumentIdentifierSerializer(many=True, read_only=True)
    latest_quote = serializers.SerializerMethodField()

    class Meta:
        model = Instrument
        fields = [
            "id",
            "instrument_type",
            "name",
            "slug",
            "description",
            "country_code",
            "currency",
            "status",
            "metadata",
            "identifiers",
            "latest_quote",
        ]

    @extend_schema_field(QuoteSerializer(allow_null=True))
    def get_latest_quote(self, obj: Instrument) -> dict | None:
        quote = get_latest_quote_for_instrument(obj)
        if quote is None:
            return None
        return QuoteSerializer(quote).data


class InstrumentFundamentalsSerializer(serializers.Serializer):
    instrument_id = serializers.UUIDField()
    slug = serializers.SlugField()
    instrument_type = serializers.CharField()
    currency = serializers.CharField()
    applicable = serializers.BooleanField()
    source = serializers.CharField(allow_null=True)
    form_type = serializers.CharField(allow_null=True)
    period_end = serializers.CharField(allow_null=True)
    metrics = serializers.DictField(child=serializers.CharField(allow_null=True))
