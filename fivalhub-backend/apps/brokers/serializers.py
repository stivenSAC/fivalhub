from rest_framework import serializers

from apps.brokers.models import Broker


class BrokerSerializer(serializers.ModelSerializer):
    min_deposit = serializers.DecimalField(
        max_digits=14, decimal_places=2, coerce_to_string=True
    )
    fx_fee_percent = serializers.DecimalField(
        max_digits=8, decimal_places=4, coerce_to_string=True
    )

    class Meta:
        model = Broker
        fields = [
            "id",
            "name",
            "slug",
            "website",
            "logo_url",
            "description_es",
            "description_en",
            "headquarters_country",
            "supported_countries",
            "regulators",
            "supported_assets",
            "base_currencies",
            "min_deposit",
            "min_deposit_currency",
            "stock_commission_text",
            "fx_fee_percent",
            "inactivity_fee_text",
            "has_fractional_shares",
            "has_demo_account",
            "affiliate_url",
        ]
        read_only_fields = fields
