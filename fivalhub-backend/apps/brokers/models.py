import uuid
from decimal import Decimal

from django.db import models


class Broker(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    website = models.URLField()
    logo_url = models.URLField(blank=True, default="")
    description_es = models.TextField(blank=True, default="")
    description_en = models.TextField(blank=True, default="")
    headquarters_country = models.CharField(max_length=3, db_index=True)
    supported_countries = models.JSONField(default=list, blank=True)
    regulators = models.JSONField(default=list, blank=True)
    supported_assets = models.JSONField(default=list, blank=True)
    base_currencies = models.JSONField(default=list, blank=True)
    min_deposit = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    min_deposit_currency = models.CharField(max_length=3, default="USD")
    stock_commission_text = models.CharField(max_length=120, default="$0")
    fx_fee_percent = models.DecimalField(
        max_digits=8,
        decimal_places=4,
        default=Decimal("0.0000"),
    )
    inactivity_fee_text = models.CharField(max_length=120, default="None")
    has_fractional_shares = models.BooleanField(default=False)
    has_demo_account = models.BooleanField(default=False)
    affiliate_url = models.URLField(blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.headquarters_country})"
