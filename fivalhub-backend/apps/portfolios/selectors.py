from uuid import UUID

from django.db.models import QuerySet

from apps.portfolios.models import Portfolio, PortfolioAsset, PortfolioTransaction


def list_portfolios_for_owner(
    *,
    owner,
    portfolio_type: str | None = None,
) -> QuerySet[Portfolio]:
    qs = Portfolio.objects.filter(owner=owner, is_active=True).select_related(
        "benchmark_instrument"
    )
    if portfolio_type:
        qs = qs.filter(portfolio_type=portfolio_type)
    return qs


def get_portfolio_for_owner(*, owner, portfolio_id: UUID) -> Portfolio | None:
    return (
        Portfolio.objects.filter(id=portfolio_id, owner=owner, is_active=True)
        .select_related("benchmark_instrument")
        .first()
    )


def list_transactions_for_portfolio(*, portfolio: Portfolio) -> QuerySet[PortfolioTransaction]:
    return portfolio.transactions.select_related("instrument").order_by(
        "-transaction_date", "-created_at"
    )


def list_assets_for_portfolio(*, portfolio: Portfolio) -> QuerySet[PortfolioAsset]:
    return portfolio.assets.select_related("instrument").order_by("instrument__name")
