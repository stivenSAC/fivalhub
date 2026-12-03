from celery import shared_task

from apps.alerts.services import evaluate_active_alerts


@shared_task(
    bind=True,
    soft_time_limit=60,
    time_limit=120,
    max_retries=3,
)
def evaluate_alerts_task(self) -> int:
    return evaluate_active_alerts()
