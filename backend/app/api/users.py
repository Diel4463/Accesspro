from fastapi import APIRouter, Depends, HTTPException, Request, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID
from app.database import get_db
from app.schemas import UserCreate, UserUpdate, UserOut
from app.models import User, UserRole
from app.services.auth import get_password_hash, get_current_user, require_admin, require_admin_supervisor
from app.services.audit import log_action

router = APIRouter(prefix="/users", tags=["Usuarios del Sistema"])


@router.get("", response_model=List[UserOut])
async def list_users(
    role: Optional[UserRole] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(require_admin_supervisor),
    db: Session = Depends(get_db),
):
    q = db.query(User)
    if role:       q = q.filter(User.role == role)
    if is_active is not None: q = q.filter(User.is_active == is_active)
    return q.order_by(User.created_at.desc()).all()


@router.post("", response_model=UserOut, status_code=201)
async def create_user(body: UserCreate, request: Request, current_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == body.email).first():
        raise HTTPException(status_code=409, detail="Email ya registrado")
    initials = "".join(w[0].upper() for w in body.full_name.split()[:2])
    user = User(email=body.email, full_name=body.full_name, hashed_password=get_password_hash(body.password), role=body.role, avatar_initials=initials)
    db.add(user); db.commit(); db.refresh(user)
    log_action(db, "user.create", user=current_user, resource="user", resource_id=user.id, description=f"Creó {user.email} [{user.role}]", request=request)
    return user


@router.get("/{user_id}", response_model=UserOut)
async def get_user(user_id: UUID, current_user: User = Depends(require_admin_supervisor), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return user


@router.patch("/{user_id}", response_model=UserOut)
async def update_user(user_id: UUID, body: UserUpdate, request: Request, current_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(status_code=404, detail="Usuario no encontrado")
    if str(user.id) == str(current_user.id) and body.role and body.role != UserRole.admin:
        raise HTTPException(status_code=400, detail="No puedes cambiar tu propio rol")
    changes = []
    if body.full_name is not None: user.full_name = body.full_name; changes.append("nombre")
    if body.role is not None:      user.role = body.role; changes.append("rol")
    if body.is_active is not None: user.is_active = body.is_active; changes.append("estado")
    if body.password:              user.hashed_password = get_password_hash(body.password); changes.append("contraseña")
    db.commit(); db.refresh(user)
    log_action(db, "user.update", user=current_user, resource="user", resource_id=user_id, description=f"Actualizó {', '.join(changes)} de {user.email}", request=request)
    return user


@router.delete("/{user_id}")
async def delete_user(user_id: UUID, request: Request, current_user: User = Depends(require_admin), db: Session = Depends(get_db)):
    if str(user_id) == str(current_user.id): raise HTTPException(status_code=400, detail="No puedes eliminarte a ti mismo")
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(status_code=404, detail="Usuario no encontrado")
    email = user.email; db.delete(user); db.commit()
    log_action(db, "user.delete", user=current_user, resource="user", resource_id=str(user_id), description=f"Eliminó {email}", request=request)
    return {"message": f"Usuario {email} eliminado"}
