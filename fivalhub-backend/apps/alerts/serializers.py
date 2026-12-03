from decimal import Decimal

from rest_framework import serializers

from apps.alerts.models import Alert, Favorite
from apps.instruments.models import Instrument


class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorite
        fields = [
            "id",
            "object_type",
            "object_id",
            "created_at",
        ]
        read_only_fields = fields


class FavoriteCreateSerializer(serializers.Serializer):
    object_type = serializers.ChoiceField(choices=Favorite.ObjectType.choices)
    object_id = serializers.UUIDField()

    def validate(self, attrs):
        if attrs["object_type"] == Favorite.ObjectType.INSTRUMENT:
            if not Instrument.objects.filter(id=attrs["object_id"]).exists():
                raise serializers.ValidationError({"object_id": "Instrument not found."})
        return attrs


class AlertSerializer(serializers.ModelSerializer):
    instrument_id = serializers.UUIDField(read_only=True)
    instrument_slug = serializers.SerializerMethodField()
    instrument_name = serializers.SerializerMethodField()
    threshold = serializers.DecimalField(
        max_digits=20, decimal_places=8, coerce_to_string=True
    )

    class Meta:
        model = Alert
        fields = [
            "id",
            "instrument_id",
            "instrument_slug",
            "instrument_name",
            "condition_type",
            "threshold",
            "currency",
            "is_active",
            "frequency",
            "last_triggered_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_instrument_slug(self, obj: Alert) -> str:
        return obj.instrument.slug

    def get_instrument_name(self, obj: Alert) -> str:
        return obj.instrument.name


class AlertCreateSerializer(serializers.Serializer):
    instrument_id = serializers.UUIDField(required=False, allow_null=True, default=None)
    instrument_slug = serializers.SlugField(required=False, allow_null=True, default=None)
    condition_type = serializers.ChoiceField(choices=Alert.ConditionType.choices)
    threshold = serializers.DecimalField(max_digits=20, decimal_places=8)
    currency = serializers.CharField(
        max_length=3, min_length=3, required=False, allow_null=True, default=None
    )
    frequency = serializers.ChoiceField(
        choices=Alert.Frequency.choices, default=Alert.Frequency.ONCE
    )

    def validate(self, attrs):
        inst_id = attrs.pop("instrument_id", None)
        inst_slug = attrs.pop("instrument_slug", None)
        instrument = None
        if inst_id is not None:
            instrument = Instrument.objects.filter(id=inst_id).first()
        elif inst_slug:
            instrument = Instrument.objects.filter(slug=inst_slug).first()

        if instrument is None:
            raise serializers.ValidationError(
                {"instrument_id": "A valid instrument_id or instrument_slug is required."}
            )

        cond = attrs["condition_type"]
        if cond in {Alert.ConditionType.PRICE_ABOVE, Alert.ConditionType.PRICE_BELOW}:
            if attrs["threshold"] <= Decimal("0"):
                raise serializers.ValidationError(
                    {"threshold": "Price threshold must be greater than 0."}
                )

        attrs["instrument"] = instrument
        return attrs


class AlertUpdateSerializer(serializers.Serializer):
    threshold = serializers.DecimalField(max_digits=20, decimal_places=8, required=False)
    is_active = serializers.BooleanField(required=False)
    frequency = serializers.ChoiceField(choices=Alert.Frequency.choices, required=False)
