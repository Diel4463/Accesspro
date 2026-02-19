import secrets
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from datetime import datetime
from app.database import get_db
from app.schemas import DeviceCreate, DeviceUpdate, DeviceOut
from app.models import Device
from app.models import User
from app.services.auth import get_current_user, require_admin_supervisor
from app.services.audit import log_action

router = APIRouter(prefix="/devices", tags=["Dispositivos"])


@router.get("", response_model=List[DeviceOut])
async def list_devices(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Device).order_by(Device.created_at.desc()).all()


@router.post("", response_model=DeviceOut, status_code=201)
async def create_device(body: DeviceCreate, request: Request, current_user: User = Depends(require_admin_supervisor), db: Session = Depends(get_db)):
    device = Device(**body.model_dump(), api_key=secrets.token_hex(32))
    db.add(device); db.commit(); db.refresh(device)
    log_action(db, "device.create", user=current_user, resource="device", resource_id=device.id, description=f"Agregó {device.name}", request=request)
    return device


@router.patch("/{device_id}", response_model=DeviceOut)
async def update_device(device_id: UUID, body: DeviceUpdate, request: Request, current_user: User = Depends(require_admin_supervisor), db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device: raise HTTPException(status_code=404, detail="Dispositivo no encontrado")
    for k, v in body.model_dump(exclude_none=True).items(): setattr(device, k, v)
    device.updated_at = datetime.utcnow(); db.commit(); db.refresh(device)
    log_action(db, "device.update", user=current_user, resource="device", resource_id=device_id, description=f"Actualizó {device.name}", request=request)
    return device


@router.delete("/{device_id}")
async def delete_device(device_id: UUID, request: Request, current_user: User = Depends(require_admin_supervisor), db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device: raise HTTPException(status_code=404, detail="Dispositivo no encontrado")
    name = device.name; db.delete(device); db.commit()
    log_action(db, "device.delete", user=current_user, resource="device", resource_id=str(device_id), description=f"Eliminó {name}", request=request)
    return {"message": f"{name} eliminado"}


@router.post("/{device_id}/ping")
async def ping_device(device_id: UUID, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device: raise HTTPException(status_code=404, detail="No encontrado")
    device.last_ping = datetime.utcnow(); db.commit()
    return {"message": "Ping registrado", "timestamp": device.last_ping}


@router.post("/{device_id}/regenerate-key", response_model=DeviceOut)
async def regenerate_key(device_id: UUID, request: Request, current_user: User = Depends(require_admin_supervisor), db: Session = Depends(get_db)):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device: raise HTTPException(status_code=404, detail="No encontrado")
    device.api_key = secrets.token_hex(32); db.commit(); db.refresh(device)
    log_action(db, "device.regenerate_key", user=current_user, resource="device", resource_id=device_id, description=f"Regeneró API key de {device.name}", request=request)
    return device
