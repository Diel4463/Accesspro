import enum, uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Enum, Text, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


# ── Enums ──────────────────────────────────────────────────────────────

class UserRole(str, enum.Enum):
    admin      = "admin"
    supervisor = "supervisor"
    operator   = "operator"

class AccessType(str, enum.Enum):
    entry = "entry"
    exit  = "exit"

class AccessStatus(str, enum.Enum):
    approved = "approved"
    denied   = "denied"

class AccessMethod(str, enum.Enum):
    rfid        = "rfid"
    fingerprint = "fingerprint"
    facial      = "facial"
    pin         = "pin"
    bluetooth   = "bluetooth"
    manual      = "manual"

class DeviceType(str, enum.Enum):
    rfid      = "rfid"
    biometric = "biometric"
    turnstile = "turnstile"
    camera    = "camera"
    facial    = "facial"
    bluetooth = "bluetooth"

class DeviceStatus(str, enum.Enum):
    online  = "online"
    offline = "offline"
    warning = "warning"


# ── Models ─────────────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"
    id              = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email           = Column(String(255), unique=True, nullable=False, index=True)
    full_name       = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role            = Column(Enum(UserRole), default=UserRole.operator, nullable=False)
    is_active       = Column(Boolean, default=True)
    avatar_initials = Column(String(4))
    created_at      = Column(DateTime, default=datetime.utcnow)
    updated_at      = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login      = Column(DateTime, nullable=True)
    audit_logs      = relationship("AuditLog", back_populates="user", foreign_keys="AuditLog.user_id")


class AccessLog(Base):
    __tablename__ = "access_logs"
    id              = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    employee_name   = Column(String(255), nullable=False)
    employee_id     = Column(String(50))
    access_type     = Column(Enum(AccessType), nullable=False)
    status          = Column(Enum(AccessStatus), nullable=False, default=AccessStatus.approved)
    method          = Column(Enum(AccessMethod), nullable=False, default=AccessMethod.rfid)
    device_name     = Column(String(255), nullable=False)
    device_location = Column(String(255))
    card_uid        = Column(String(100))           # UID tarjeta NFC/RFID
    notes           = Column(Text)
    timestamp       = Column(DateTime, default=datetime.utcnow, index=True)
    registered_by   = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    registrar       = relationship("User", foreign_keys=[registered_by])


class Device(Base):
    __tablename__ = "devices"
    id               = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name             = Column(String(255), nullable=False)
    device_type      = Column(Enum(DeviceType), nullable=False, default=DeviceType.rfid)
    location         = Column(String(255), nullable=False)
    ip_address       = Column(String(45))
    firmware_version = Column(String(50))
    api_key          = Column(String(64))           # Clave para autenticar el dispositivo
    status           = Column(Enum(DeviceStatus), nullable=False, default=DeviceStatus.online)
    is_active        = Column(Boolean, default=True)
    last_ping        = Column(DateTime)
    created_at       = Column(DateTime, default=datetime.utcnow)
    updated_at       = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AuthorizedCard(Base):
    """Tarjetas NFC/RFID autorizadas en el sistema."""
    __tablename__ = "authorized_cards"
    id            = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    uid           = Column(String(100), unique=True, nullable=False, index=True)
    employee_name = Column(String(255), nullable=False)
    employee_id   = Column(String(50))
    is_active     = Column(Boolean, default=True)
    access_level  = Column(String(50), default="basic")   # basic, intermediate, high, total
    valid_from    = Column(DateTime, default=datetime.utcnow)
    valid_until   = Column(DateTime, nullable=True)
    created_at    = Column(DateTime, default=datetime.utcnow)
    notes         = Column(Text)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id          = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id     = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    action      = Column(String(100), nullable=False)
    resource    = Column(String(100))
    resource_id = Column(String(100))
    description = Column(Text)
    ip_address  = Column(String(45))
    user_agent  = Column(String(500))
    extra_data  = Column(JSON)
    timestamp   = Column(DateTime, default=datetime.utcnow, index=True)
    user        = relationship("User", back_populates="audit_logs", foreign_keys=[user_id])
