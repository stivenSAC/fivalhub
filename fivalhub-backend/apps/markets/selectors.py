from apps.markets.models import Exchange, Market


def list_active_markets():
    return Market.objects.filter(is_active=True).order_by("name")


def list_active_exchanges(*, market_code: str | None = None):
    qs = Exchange.objects.select_related("market").filter(is_active=True)
    if market_code:
        qs = qs.filter(market__code__iexact=market_code)
    return qs.order_by("mic_code")
