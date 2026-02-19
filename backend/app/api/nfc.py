"""
Endpoint para integración con lectores NFC/RFID físicos.
Los dispositivos (ESP32, etc.) hacen POST a /api/nfc/read con el UID de la tarjeta.
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.schemas import NFCReadRequest, CardCreate, CardOut
from app.models import AuthorizedCard, AccessLog, AccessType, AccessStatus, AccessMethod, Device, User
from app.services.auth import get_current_user, require_admin_supervisor
from app.services.audit import log_action
from typing import List

router = APIRouter(prefix="/nfc", tags=["NFC / RFID"])


@router.post("/read")
async def nfc_read(body: NFCReadRequest, request: Request, db: Session = Depends(get_db)):
    """
    Endpoint que llaman los dispositivos físicos al leer una tarjeta.
    Autenticación por API key del dispositivo (device_api_key en el body o header X-Device-Key).

    Responde con {"access": "granted"|"denied", "employee": "...", "message": "..."}
    """
    # Verificar API key del dispositivo (opcional si está configurado)
    device = None
    api_key = body.device_api_key or request.headers.get("X-Device-Key")
    if body.device_id:
        device = db.query(Device).filter(Device.id == body.device_id).first()
        if device and device.api_key and api_key != device.api_key:
            raise HTTPException(status_code=401, detail="API key de dispositivo inválida")
        if device:
            device.last_ping = datetime.utcnow()

    # Buscar tarjeta autorizada
    card = db.query(AuthorizedCard).filter(
        AuthorizedCard.uid == body.uid.upper().strip(),
        AuthorizedCard.is_active == True,
    ).first()

    if card:
        # Verificar vigencia
        if card.valid_until and card.valid_until < datetime.utcnow():
            card.is_active = False
            db.commit()
            access_status = AccessStatus.denied
            msg = "Tarjeta vencida"
        else:
            access_status = AccessStatus.approved
            msg = f"Bienvenido, {card.employee_name}"
    else:
        access_status = AccessStatus.denied
        msg = "Tarjeta no autorizada"

    # Registrar acceso
    log_entry = AccessLog(
        employee_name=card.employee_name if card else "Desconocido",
        employee_id=card.employee_id if card else None,
        access_type=AccessType.entry,
        status=access_status,
        method=AccessMethod.rfid,
        device_name=device.name if device else (body.device_id or "Lector externo"),
        device_location=device.location if device else None,
        card_uid=body.uid.upper(),
    )
    db.add(log_entry)
    db.commit()

    return {
        "access": "granted" if access_status == AccessStatus.approved else "denied",
        "employee": card.employee_name if card else None,
        "message": msg,
        "log_id": str(log_entry.id),
    }


# ── Gestión de tarjetas autorizadas ──────────────────────────────────

@router.get("/cards", response_model=List[CardOut])
async def list_cards(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(AuthorizedCard).order_by(AuthorizedCard.employee_name).all()


@router.post("/cards", response_model=CardOut, status_code=201)
async def add_card(body: CardCreate, request: Request, current_user: User = Depends(require_admin_supervisor), db: Session = Depends(get_db)):
    existing = db.query(AuthorizedCard).filter(AuthorizedCard.uid == body.uid.upper()).first()
    if existing:
        raise HTTPException(status_code=409, detail="UID ya registrado")
    card = AuthorizedCard(**body.model_dump(), uid=body.uid.upper())
    db.add(card); db.commit(); db.refresh(card)
    log_action(db, "card.create", user=current_user, resource="card", resource_id=card.id,
               description=f"Registró tarjeta {card.uid} para {card.employee_name}", request=request)
    return card


@router.delete("/cards/{card_id}")
async def delete_card(card_id, request: Request, current_user: User = Depends(require_admin_supervisor), db: Session = Depends(get_db)):
    from uuid import UUID
    card = db.query(AuthorizedCard).filter(AuthorizedCard.id == card_id).first()
    if not card: raise HTTPException(status_code=404, detail="Tarjeta no encontrada")
    db.delete(card); db.commit()
    log_action(db, "card.delete", user=current_user, resource="card", resource_id=str(card_id),
               description=f"Eliminó tarjeta de {card.employee_name}", request=request)
    return {"message": "Tarjeta eliminada"}
