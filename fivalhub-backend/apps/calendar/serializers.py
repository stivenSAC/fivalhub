from zoneinfo import ZoneInfo

from rest_framework import serializers

from apps.calendar.models import EconomicEvent


class EconomicEventSerializer(serializers.ModelSerializer):
    scheduled_at_local = serializers.SerializerMethodField()
    timezone = serializers.SerializerMethodField()
    source_name = serializers.SerializerMethodField()
    source_code = serializers.SerializerMethodField()
    instrument_slug = serializers.SerializerMethodField()

    class Meta:
        model = EconomicEvent
        fields = [
            "id",
            "country_code",
            "title",
            "category",
            "importance",
            "scheduled_at",
            "scheduled_at_local",
            "timezone",
            "previous_value",
            "consensus_value",
            "actual_value",
            "currency",
            "source_name",
            "source_code",
            "instrument_slug",
        ]
        read_only_fields = fields

    def _target_tz(self) -> ZoneInfo:
        return self.context.get("tz") or ZoneInfo("UTC")

    def get_scheduled_at_local(self, obj: EconomicEvent) -> str:
        return obj.scheduled_at.astimezone(self._target_tz()).isoformat()

    def get_timezone(self, obj: EconomicEvent) -> str:
        return str(self._target_tz())

    def get_source_name(self, obj: EconomicEvent) -> str:
        return obj.source.name

    def get_source_code(self, obj: EconomicEvent) -> str:
        return obj.source.code

    def get_instrument_slug(self, obj: EconomicEvent) -> str | None:
        return obj.instrument.slug if obj.instrument else None
