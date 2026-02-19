from sqlalchemy.orm import Session
from app.models import AuditLog, User
from typing import Optional
from fastapi import Request


def log_action(
    db: Session,
    action: str,
    user: Optional[User] = None,
    resource: Optional[str] = None,
    resource_id=None,
    description: Optional[str] = None,
    request: Optional[Request] = None,
    extra_data: Optional[dict] = None,
):
    ip = ua = None
    if request:
        # Support X-Forwarded-For (behind nginx/load balancer)
        ip = request.headers.get("X-Forwarded-For", "").split(",")[0].strip() or (request.client.host if request.client else None)
        ua = request.headers.get("user-agent", "")[:500]

    entry = AuditLog(
        user_id=user.id if user else None,
        action=action,
        resource=resource,
        resource_id=str(resource_id) if resource_id else None,
        description=description,
        ip_address=ip,
        user_agent=ua,
        extra_data=extra_data,
    )
    db.add(entry)
    db.commit()
    return entry
