import uuid

from django.db import models


class NewsSource(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        PAUSED = "PAUSED", "Paused"
        DISABLED = "DISABLED", "Disabled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=64, unique=True)
    website = models.URLField()
    feed_url = models.URLField(blank=True, default="")
    license_type = models.CharField(max_length=64, default="RSS_SUMMARY_ONLY")
    attribution_required = models.BooleanField(default=True)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.status})"


class NewsArticle(models.Model):
    class Category(models.TextChoices):
        MARKETS = "MARKETS", "Markets"
        MACRO = "MACRO", "Macroeconomy"
        CRYPTO = "CRYPTO", "Crypto"
        EARNINGS = "EARNINGS", "Earnings"
        PERSONAL_FINANCE = "PERSONAL_FINANCE", "Personal Finance"
        GENERAL = "GENERAL", "General"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source = models.ForeignKey(
        NewsSource,
        on_delete=models.PROTECT,
        related_name="articles",
    )
    title = models.CharField(max_length=300)
    summary = models.TextField(blank=True, default="")
    original_url = models.URLField(max_length=500)
    published_at = models.DateTimeField(db_index=True)
    language = models.CharField(max_length=5, default="en", db_index=True)
    category = models.CharField(
        max_length=24,
        choices=Category.choices,
        default=Category.MARKETS,
        db_index=True,
    )
    content_hash = models.CharField(max_length=64, unique=True)
    related_instruments = models.ManyToManyField(
        "instruments.Instrument",
        blank=True,
        related_name="news_articles",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]
        indexes = [
            models.Index(
                fields=["language", "-published_at"],
                name="news_art_lang_pub_idx",
            ),
            models.Index(
                fields=["category", "-published_at"],
                name="news_art_cat_pub_idx",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.title[:60]} ({self.source_id})"
