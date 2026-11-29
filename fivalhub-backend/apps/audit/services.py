from apps.audit.models import AuditLog


def log_event(*, user=None, action, ip_address=None, user_agent=None, payload=None) -> AuditLog:
    return AuditLog.objects.create(
        user=user,
        action=action,
        ip_address=ip_address,
        user_agent=user_agent or "",
        payload=payload or {},
    )
