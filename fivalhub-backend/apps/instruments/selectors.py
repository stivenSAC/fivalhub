from uuid import UUID

from django.db.models import Q

from apps.instruments.models import Instrument

ALLOWED_ORDERING = {"name", "-name", "instrument_type", "-instrument_type", "created_at", "-created_at"}


def search_instruments(
    *,
    country: str | None = None,
    exchange: str | None = None,
    instrument_type: str | None = None,
    currency: str | None = None,
    search: str | None = None,
    ordering: str | None = None,
):
    qs = Instrument.objects.filter(status=Instrument.Status.ACTIVE).prefetch_related(
        "identifiers__exchange",
        "identifiers__provider",
    )

    if country:
        qs = qs.filter(country_code__iexact=country)
    if instrument_type:
        qs = qs.filter(instrument_type__iexact=instrument_type)
    if currency:
        qs = qs.filter(currency__iexact=currency)
    if exchange:
        qs = qs.filter(identifiers__exchange__mic_code__iexact=exchange)
    if search:
        qs = qs.filter(
            Q(name__icontains=search)
            | Q(slug__icontains=search)
            | Q(description__icontains=search)
            | Q(identifiers__identifier_value__icontains=search)
        )

    qs = qs.distinct()
    order_field = ordering if ordering in ALLOWED_ORDERING else "name"
    return qs.order_by(order_field)


def get_instrument_by_id_or_slug(id_or_slug: str) -> Instrument | None:
    qs = Instrument.objects.prefetch_related(
        "identifiers__exchange",
        "identifiers__provider",
    )
    try:
        parsed_uuid = UUID(id_or_slug)
    except (ValueError, TypeError):
        return qs.filter(slug=id_or_slug).first()
    return qs.filter(id=parsed_uuid).first()
