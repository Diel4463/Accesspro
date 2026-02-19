from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime, date
from app.database import get_db
from app.schemas import AccessLogCreate, AccessLogOut, AccessLogList, DashboardStats
from app.models import AccessLog, AccessType, AccessStatus, Device, DeviceStatus, User
from app.services.auth import get_current_user
from app.services.audit import log_action

router = APIRouter(prefix="/access-logs", tags=["Registro de Accesos"])


@router.get("", response_model=AccessLogList)
async def list_logs(
    skip: int = Query(0, ge=0), limit: int = Query(50, le=200),
    status: Optional[AccessStatus] = None, access_type: Optional[AccessType] = None,
    device_name: Optional[str] = None, employee_name: Optional[str] = None,
    date_from: Optional[date] = None, date_to: Optional[date] = None,
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db),
):
    q = db.query(AccessLog)
    if status:        q = q.filter(AccessLog.status == status)
    if access_type:   q = q.filter(AccessLog.access_type == access_type)
    if device_name:   q = q.filter(AccessLog.device_name.ilike(f"%{device_name}%"))
    if employee_name: q = q.filter(AccessLog.employee_name.ilike(f"%{employee_name}%"))
    if date_from:     q = q.filter(AccessLog.timestamp >= datetime.combine(date_from, datetime.min.time()))
    if date_to:       q = q.filter(AccessLog.timestamp <= datetime.combine(date_to, datetime.max.time()))
    total = q.count()
    items = q.order_by(AccessLog.timestamp.desc()).offset(skip).limit(limit).all()
    return AccessLogList(total=total, items=items)


@router.post("", response_model=AccessLogOut, status_code=201)
async def create_log(body: AccessLogCreate, request: Request, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    log = AccessLog(**body.model_dump(), registered_by=current_user.id)
    db.add(log); db.commit(); db.refresh(log)
    log_action(db, "access_log.create", user=current_user, resource="access_log", resource_id=log.id,
               description=f"{body.access_type} de {body.employee_name} en {body.device_name}", request=request)
    return log


@router.get("/stats/dashboard", response_model=DashboardStats)
async def dashboard_stats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today_start = datetime.combine(date.today(), datetime.min.time())
    entries = db.query(AccessLog).filter(AccessLog.timestamp >= today_start, AccessLog.access_type == AccessType.entry, AccessLog.status == AccessStatus.approved).count()
    exits   = db.query(AccessLog).filter(AccessLog.timestamp >= today_start, AccessLog.access_type == AccessType.exit,  AccessLog.status == AccessStatus.approved).count()
    denied  = db.query(AccessLog).filter(AccessLog.timestamp >= today_start, AccessLog.status == AccessStatus.denied).count()
    return DashboardStats(
        present_today=max(0, entries - exits), entries_today=entries, exits_today=exits, denied_today=denied,
        total_employees=db.query(User).count(),
        active_devices=db.query(Device).filter(Device.status == DeviceStatus.online).count(),
        offline_devices=db.query(Device).filter(Device.status == DeviceStatus.offline).count(),
    )


@router.get("/stats/hourly")
async def hourly_stats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today_start = datetime.combine(date.today(), datetime.min.time())
    rows = db.query(
        func.date_part('hour', AccessLog.timestamp).label('hour'),
        AccessLog.access_type, func.count().label('count'),
    ).filter(AccessLog.timestamp >= today_start).group_by('hour', AccessLog.access_type).all()
    hours = {str(h): {"entries": 0, "exits": 0} for h in range(24)}
    for r in rows:
        h = str(int(r.hour))
        if r.access_type == AccessType.entry: hours[h]["entries"] = r.count
        else: hours[h]["exits"] = r.count
    return hours
