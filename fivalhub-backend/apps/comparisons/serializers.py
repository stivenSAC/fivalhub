from rest_framework import serializers

from apps.market_data.serializers import QuoteSerializer


class InstrumentComparisonRequestSerializer(serializers.Serializer):
    instruments = serializers.ListField(
        child=serializers.CharField(max_length=220),
        min_length=2,
        max_length=5,
    )
    range = serializers.ChoiceField(
        choices=["1M", "3M", "1Y", "5Y", "MAX"],
        default="1M",
    )


class NormalizedSeriesPointSerializer(serializers.Serializer):
    timestamp = serializers.DateTimeField()
    close = serializers.DecimalField(max_digits=20, decimal_places=8, coerce_to_string=True)
    normalized_value = serializers.DecimalField(
        max_digits=12, decimal_places=2, coerce_to_string=True
    )


class ComparedInstrumentSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    name = serializers.CharField()
    slug = serializers.SlugField()
    instrument_type = serializers.CharField()
    currency = serializers.CharField()
    country_code = serializers.CharField(allow_blank=True)
    ticker = serializers.CharField(allow_null=True)
    latest_quote = QuoteSerializer(allow_null=True)
    period_return_percent = serializers.DecimalField(
        max_digits=12,
        decimal_places=4,
        coerce_to_string=True,
        allow_null=True,
    )
    normalized_series = NormalizedSeriesPointSerializer(many=True)


class InstrumentComparisonResponseSerializer(serializers.Serializer):
    range = serializers.CharField()
    currencies = serializers.ListField(child=serializers.CharField())
    mixed_currencies = serializers.BooleanField()
    instruments = ComparedInstrumentSerializer(many=True)
