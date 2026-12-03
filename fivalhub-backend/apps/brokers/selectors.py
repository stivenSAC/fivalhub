from django.db.models import Q

from apps.brokers.models import Broker


def list_brokers(
    *,
    country: str | None = None,
    regulator: str | None = None,
    asset_type: str | None = None,
    query: str | None = None,
) -> list[Broker]:
    qs = Broker.objects.filter(is_active=True)
    if query:
        qs = qs.filter(
            Q(name__icontains=query)
            | Q(description_es__icontains=query)
            | Q(description_en__icontains=query)
        )
    brokers = list(qs.order_by("name"))

    if country:
        code = country.upper()
        brokers = [
            b
            for b in brokers
            if code in [str(c).upper() for c in (b.supported_countries or [])]
            or b.headquarters_country.upper() == code
        ]
    if regulator:
        reg = regulator.upper()
        brokers = [
            b for b in brokers if reg in [str(r).upper() for r in (b.regulators or [])]
        ]
    if asset_type:
        atype = asset_type.upper()
        brokers = [
            b for b in brokers if atype in [str(a).upper() for a in (b.supported_assets or [])]
        ]

    return brokers


def get_broker_by_slug(*, slug: str) -> Broker | None:
    return Broker.objects.filter(slug=slug, is_active=True).first()
