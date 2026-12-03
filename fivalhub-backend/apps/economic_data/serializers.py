from rest_framework import serializers

from apps.economic_data.models import EconomicIndicator, EconomicObservation


class EconomyCountrySerializer(serializers.Serializer):
    country_code = serializers.CharField()
    indicators_count = serializers.IntegerField()
    latest_period_date = serializers.DateField(allow_null=True)


class EconomicObservationSerializer(serializers.ModelSerializer):
    value = serializers.DecimalField(
        max_digits=24, decimal_places=6, coerce_to_string=True
    )
    source_name = serializers.SerializerMethodField()
    source_code = serializers.SerializerMethodField()

    class Meta:
        model = EconomicObservation
        fields = [
            "id",
            "period_date",
            "value",
            "publication_date",
            "revision_date",
            "source_name",
            "source_code",
        ]
        read_only_fields = fields

    def get_source_name(self, obj: EconomicObservation) -> str:
        return obj.source.name

    def get_source_code(self, obj: EconomicObservation) -> str:
        return obj.source.code


class EconomicIndicatorSerializer(serializers.ModelSerializer):
    source_name = serializers.SerializerMethodField()
    source_code = serializers.SerializerMethodField()
    attribution_text = serializers.SerializerMethodField()
    latest_value = serializers.SerializerMethodField()
    latest_period_date = serializers.SerializerMethodField()
    latest_publication_date = serializers.SerializerMethodField()

    class Meta:
        model = EconomicIndicator
        fields = [
            "id",
            "name",
            "code",
            "country_code",
            "unit",
            "frequency",
            "description",
            "source_name",
            "source_code",
            "attribution_text",
            "latest_value",
            "latest_period_date",
            "latest_publication_date",
        ]
        read_only_fields = fields

    def _latest_obs(self, obj: EconomicIndicator) -> EconomicObservation | None:
        if not hasattr(obj, "_cached_latest_obs"):
            obj._cached_latest_obs = obj.observations.order_by("-period_date").first()
        return obj._cached_latest_obs

    def get_source_name(self, obj: EconomicIndicator) -> str:
        return obj.source.name

    def get_source_code(self, obj: EconomicIndicator) -> str:
        return obj.source.code

    def get_attribution_text(self, obj: EconomicIndicator) -> str:
        return obj.source.attribution_text or obj.source.name

    def get_latest_value(self, obj: EconomicIndicator) -> str | None:
        obs = self._latest_obs(obj)
        return str(obs.value) if obs is not None else None

    def get_latest_period_date(self, obj: EconomicIndicator) -> str | None:
        obs = self._latest_obs(obj)
        return obs.period_date.isoformat() if obs is not None else None

    def get_latest_publication_date(self, obj: EconomicIndicator) -> str | None:
        obs = self._latest_obs(obj)
        return obs.publication_date.isoformat() if (obs and obs.publication_date) else None


class EconomicIndicatorHistorySerializer(serializers.Serializer):
    indicator = EconomicIndicatorSerializer()
    observations = EconomicObservationSerializer(many=True)
