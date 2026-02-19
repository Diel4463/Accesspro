from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
from app.database import get_db
from app.schemas import AuditLogOut, AuditLogList
from app.models import AuditLog, User
from app.services.auth import require_admin_supervisor

router = APIRouter(prefix="/audit", tags=["Auditoría"])


@router.get("", response_model=AuditLogList)
async def list_audit(
    skip: int = Query(0, ge=0), limit: int = Query(50, le=200),
    user_id: Optional[UUID] = None, action: Optional[str] = None, resource: Optional[str] = None,
    current_user: User = Depends(require_admin_supervisor), db: Session = Depends(get_db),
):
    q = db.query(AuditLog)
    if user_id:  q = q.filter(AuditLog.user_id == user_id)
    if action:   q = q.filter(AuditLog.action.ilike(f"%{action}%"))
    if resource: q = q.filter(AuditLog.resource == resource)
    total = q.count()
    items = q.order_by(AuditLog.timestamp.desc()).offset(skip).limit(limit).all()
    return AuditLogList(total=total, items=items)
