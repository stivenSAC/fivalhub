import uuid

from django.db import models


class DataProvider(models.Model):
    class Category(models.TextChoices):
        MARKET = "MARKET", "Market"
        CRYPTO = "CRYPTO", "Crypto"
        FX = "FX", "FX"
        ECONOMIC = "ECONOMIC", "Economic"
        NEWS = "NEWS", "News"
        AI = "AI", "AI"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        PAUSED = "PAUSED", "Paused"
        DISABLED = "DISABLED", "Disabled"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=64, unique=True)
    category = models.CharField(max_length=20, choices=Category.choices)
    base_url = models.URLField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    license_type = models.CharField(max_length=80, default="FREE_TIER")
    commercial_usage_allowed = models.BooleanField(default=False)
    redistribution_allowed = models.BooleanField(default=False)
    attribution_required = models.BooleanField(default=True)
    attribution_text = models.CharField(max_length=255, blank=True)
    rate_limit_config = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.code} ({self.category})"


class DataIngestionJob(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        RUNNING = "RUNNING", "Running"
        SUCCESS = "SUCCESS", "Success"
        PARTIAL = "PARTIAL", "Partial"
        FAILED = "FAILED", "Failed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    provider = models.ForeignKey(
        DataProvider,
        on_delete=models.PROTECT,
        related_name="ingestion_jobs",
    )
    job_type = models.CharField(max_length=64)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    records_processed = models.PositiveIntegerField(default=0)
    records_failed = models.PositiveIntegerField(default=0)
    error_summary = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.provider.code}:{self.job_type} [{self.status}]"
