from rest_framework import serializers

from apps.market_data.models import FXRate, HistoricalPrice, Quote


class QuoteSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    instrument_id = serializers.UUIDField()
    provider_code = serializers.CharField()
    provider_name = serializers.CharField()
    attribution_text = serializers.CharField(allow_blank=True)
    price = serializers.DecimalField(max_digits=20, decimal_places=8, coerce_to_string=True)
    currency = serializers.CharField()
    change = serializers.DecimalField(
        max_digits=20,
        decimal_places=8,
        coerce_to_string=True,
        allow_null=True,
    )
    change_percent = serializers.DecimalField(
        max_digits=12,
        decimal_places=4,
        coerce_to_string=True,
        allow_null=True,
    )
    volume = serializers.DecimalField(
        max_digits=24,
        decimal_places=4,
        coerce_to_string=True,
        allow_null=True,
    )
    market_timestamp = serializers.DateTimeField()
    received_timestamp = serializers.DateTimeField()
    data_status = serializers.ChoiceField(choices=Quote.DataStatus.choices)
    validation_status = serializers.ChoiceField(choices=Quote.ValidationStatus.choices)


class HistoricalPriceSerializer(serializers.ModelSerializer):
    provider_code = serializers.CharField(source="provider.code", read_only=True)
    open = serializers.DecimalField(max_digits=20, decimal_places=8, coerce_to_string=True)
    high = serializers.DecimalField(max_digits=20, decimal_places=8, coerce_to_string=True)
    low = serializers.DecimalField(max_digits=20, decimal_places=8, coerce_to_string=True)
    close = serializers.DecimalField(max_digits=20, decimal_places=8, coerce_to_string=True)
    adjusted_close = serializers.DecimalField(
        max_digits=20,
        decimal_places=8,
        coerce_to_string=True,
        allow_null=True,
    )
    volume = serializers.DecimalField(
        max_digits=24,
        decimal_places=4,
        coerce_to_string=True,
        allow_null=True,
    )

    class Meta:
        model = HistoricalPrice
        fields = [
            "id",
            "interval",
            "timestamp",
            "open",
            "high",
            "low",
            "close",
            "adjusted_close",
            "volume",
            "provider_code",
        ]


class FXRateSerializer(serializers.ModelSerializer):
    provider_code = serializers.CharField(source="provider.code", read_only=True)
    rate = serializers.DecimalField(max_digits=20, decimal_places=8, coerce_to_string=True)

    class Meta:
        model = FXRate
        fields = [
            "id",
            "base_currency",
            "quote_currency",
            "rate",
            "timestamp",
            "is_eod",
            "provider_code",
        ]
