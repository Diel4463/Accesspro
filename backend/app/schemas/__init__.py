from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from app.models import UserRole, AccessType, AccessStatus, AccessMethod, DeviceType, DeviceStatus


# ── Auth ───────────────────────────────────────────────
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"

class PasswordChange(BaseModel):
    current_password: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def strong_password(cls, v):
        if len(v) < 8:
            raise ValueError("Mínimo 8 caracteres")
        return v


# ── Users ──────────────────────────────────────────────
class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    role: UserRole = UserRole.operator

    @field_validator("password")
    @classmethod
    def strong_password(cls, v):
        if len(v) < 8:
            raise ValueError("Mínimo 8 caracteres")
        return v

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None

class UserOut(BaseModel):
    id: UUID
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    model_config = {"from_attributes": True}


# ── Access Logs ────────────────────────────────────────
class AccessLogCreate(BaseModel):
    employee_name: str
    employee_id: Optional[str] = None
    access_type: AccessType
    status: AccessStatus = AccessStatus.approved
    method: AccessMethod = AccessMethod.rfid
    device_name: str
    device_location: Optional[str] = None
    card_uid: Optional[str] = None
    notes: Optional[str] = None

class AccessLogOut(BaseModel):
    id: UUID
    employee_name: str
    employee_id: Optional[str]
    access_type: AccessType
    status: AccessStatus
    method: AccessMethod
    device_name: str
    device_location: Optional[str]
    card_uid: Optional[str]
    notes: Optional[str]
    timestamp: datetime
    registered_by: Optional[UUID]
    model_config = {"from_attributes": True}

class AccessLogList(BaseModel):
    total: int
    items: List[AccessLogOut]


# ── Devices ────────────────────────────────────────────
class DeviceCreate(BaseModel):
    name: str
    device_type: DeviceType = DeviceType.rfid
    location: str
    ip_address: Optional[str] = None
    firmware_version: Optional[str] = None

class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    ip_address: Optional[str] = None
    firmware_version: Optional[str] = None
    status: Optional[DeviceStatus] = None
    is_active: Optional[bool] = None

class DeviceOut(BaseModel):
    id: UUID
    name: str
    device_type: DeviceType
    location: str
    ip_address: Optional[str]
    firmware_version: Optional[str]
    api_key: Optional[str]
    status: DeviceStatus
    is_active: bool
    last_ping: Optional[datetime]
    created_at: datetime
    model_config = {"from_attributes": True}


# ── Authorized Cards ───────────────────────────────────
class CardCreate(BaseModel):
    uid: str
    employee_name: str
    employee_id: Optional[str] = None
    access_level: str = "basic"
    valid_until: Optional[datetime] = None
    notes: Optional[str] = None

class CardOut(BaseModel):
    id: UUID
    uid: str
    employee_name: str
    employee_id: Optional[str]
    is_active: bool
    access_level: str
    valid_from: datetime
    valid_until: Optional[datetime]
    model_config = {"from_attributes": True}

class NFCReadRequest(BaseModel):
    uid: str
    device_id: Optional[str] = None
    device_api_key: Optional[str] = None


# ── Dashboard ──────────────────────────────────────────
class DashboardStats(BaseModel):
    present_today: int
    entries_today: int
    exits_today: int
    denied_today: int
    total_employees: int
    active_devices: int
    offline_devices: int


# ── Audit ──────────────────────────────────────────────
class AuditLogOut(BaseModel):
    id: UUID
    user_id: Optional[UUID]
    action: str
    resource: Optional[str]
    resource_id: Optional[str]
    description: Optional[str]
    ip_address: Optional[str]
    timestamp: datetime
    model_config = {"from_attributes": True}

class AuditLogList(BaseModel):
    total: int
    items: List[AuditLogOut]


TokenResponse.model_rebuild()
