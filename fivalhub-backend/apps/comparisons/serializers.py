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


class BrokerComparisonRequestSerializer(serializers.Serializer):
    brokers = serializers.ListField(
        child=serializers.CharField(max_length=140),
        min_length=2,
        max_length=5,
    )
    country_code = serializers.CharField(
        max_length=3, required=False, allow_null=True, allow_blank=True, default=None
    )


class ComparedBrokerSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    name = serializers.CharField()
    slug = serializers.SlugField()
    website = serializers.URLField()
    headquarters_country = serializers.CharField()
    supported_countries = serializers.ListField(child=serializers.CharField())
    regulators = serializers.ListField(child=serializers.CharField())
    supported_assets = serializers.ListField(child=serializers.CharField())
    base_currencies = serializers.ListField(child=serializers.CharField())
    min_deposit = serializers.DecimalField(
        max_digits=14, decimal_places=2, coerce_to_string=True
    )
    min_deposit_currency = serializers.CharField()
    stock_commission_text = serializers.CharField()
    fx_fee_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, coerce_to_string=True
    )
    inactivity_fee_text = serializers.CharField()
    has_fractional_shares = serializers.BooleanField()
    has_demo_account = serializers.BooleanField()
    available_in_country = serializers.BooleanField(allow_null=True)


class BrokerComparisonResponseSerializer(serializers.Serializer):
    country_code = serializers.CharField(allow_null=True)
    lowest_min_deposit_slug = serializers.SlugField()
    lowest_fx_fee_slug = serializers.SlugField()
    common_regulators = serializers.ListField(child=serializers.CharField())
    brokers = ComparedBrokerSerializer(many=True)
