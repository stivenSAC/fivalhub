import uuid

from django.db import models


class Instrument(models.Model):
    class InstrumentType(models.TextChoices):
        STOCK = "STOCK", "Stock"
        ETF = "ETF", "ETF"
        FUND = "FUND", "Fund"
        BOND = "BOND", "Bond"
        CRYPTO = "CRYPTO", "Crypto"
        FOREX = "FOREX", "Forex"
        COMMODITY = "COMMODITY", "Commodity"
        INDEX = "INDEX", "Index"
        REIT = "REIT", "REIT"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        INACTIVE = "INACTIVE", "Inactive"
        DELISTED = "DELISTED", "Delisted"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    instrument_type = models.CharField(
        max_length=20,
        choices=InstrumentType.choices,
        db_index=True,
    )
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    description = models.TextField(blank=True)
    country_code = models.CharField(max_length=2, blank=True, db_index=True)
    currency = models.CharField(max_length=3, default="USD", db_index=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.instrument_type})"


class InstrumentIdentifier(models.Model):
    class IdentifierType(models.TextChoices):
        TICKER = "TICKER", "Ticker"
        ISIN = "ISIN", "ISIN"
        FIGI = "FIGI", "FIGI"
        COINGECKO_ID = "COINGECKO_ID", "CoinGecko ID"
        PROVIDER_SYMBOL = "PROVIDER_SYMBOL", "Provider Symbol"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    instrument = models.ForeignKey(
        Instrument,
        on_delete=models.CASCADE,
        related_name="identifiers",
    )
    identifier_type = models.CharField(max_length=24, choices=IdentifierType.choices)
    identifier_value = models.CharField(max_length=120, db_index=True)
    exchange = models.ForeignKey(
        "markets.Exchange",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="instrument_identifiers",
    )
    provider = models.ForeignKey(
        "data_engine.DataProvider",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="instrument_identifiers",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["identifier_type", "identifier_value", "exchange", "provider"],
                name="instruments_identifier_unique_scope",
            ),
        ]
        indexes = [
            models.Index(fields=["identifier_type", "identifier_value"]),
        ]

    def __str__(self) -> str:
        return f"{self.identifier_type}:{self.identifier_value}"
