"""initial schema

Revision ID: 001_initial
Revises:
Create Date: 2025-01-01 00:00:00
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('email', sa.String(255), unique=True, nullable=False),
        sa.Column('full_name', sa.String(255), nullable=False),
        sa.Column('hashed_password', sa.String(255), nullable=False),
        sa.Column('role', sa.Enum('admin','supervisor','operator', name='userrole'), nullable=False),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('avatar_initials', sa.String(4)),
        sa.Column('created_at', sa.DateTime()),
        sa.Column('updated_at', sa.DateTime()),
        sa.Column('last_login', sa.DateTime()),
    )
    op.create_index('ix_users_email', 'users', ['email'])

    op.create_table('devices',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('device_type', sa.Enum('rfid','biometric','turnstile','camera','facial','bluetooth', name='devicetype'), nullable=False),
        sa.Column('location', sa.String(255), nullable=False),
        sa.Column('ip_address', sa.String(45)),
        sa.Column('firmware_version', sa.String(50)),
        sa.Column('api_key', sa.String(64)),
        sa.Column('status', sa.Enum('online','offline','warning', name='devicestatus'), nullable=False),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('last_ping', sa.DateTime()),
        sa.Column('created_at', sa.DateTime()),
        sa.Column('updated_at', sa.DateTime()),
    )

    op.create_table('authorized_cards',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('uid', sa.String(100), unique=True, nullable=False),
        sa.Column('employee_name', sa.String(255), nullable=False),
        sa.Column('employee_id', sa.String(50)),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('access_level', sa.String(50), default='basic'),
        sa.Column('valid_from', sa.DateTime()),
        sa.Column('valid_until', sa.DateTime()),
        sa.Column('created_at', sa.DateTime()),
        sa.Column('notes', sa.Text()),
    )
    op.create_index('ix_authorized_cards_uid', 'authorized_cards', ['uid'])

    op.create_table('access_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('employee_name', sa.String(255), nullable=False),
        sa.Column('employee_id', sa.String(50)),
        sa.Column('access_type', sa.Enum('entry','exit', name='accesstype'), nullable=False),
        sa.Column('status', sa.Enum('approved','denied', name='accessstatus'), nullable=False),
        sa.Column('method', sa.Enum('rfid','fingerprint','facial','pin','bluetooth','manual', name='accessmethod'), nullable=False),
        sa.Column('device_name', sa.String(255), nullable=False),
        sa.Column('device_location', sa.String(255)),
        sa.Column('card_uid', sa.String(100)),
        sa.Column('notes', sa.Text()),
        sa.Column('timestamp', sa.DateTime()),
        sa.Column('registered_by', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=True),
    )
    op.create_index('ix_access_logs_timestamp', 'access_logs', ['timestamp'])

    op.create_table('audit_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id'), nullable=True),
        sa.Column('action', sa.String(100), nullable=False),
        sa.Column('resource', sa.String(100)),
        sa.Column('resource_id', sa.String(100)),
        sa.Column('description', sa.Text()),
        sa.Column('ip_address', sa.String(45)),
        sa.Column('user_agent', sa.String(500)),
        sa.Column('extra_data', postgresql.JSON()),
        sa.Column('timestamp', sa.DateTime()),
    )
    op.create_index('ix_audit_logs_timestamp', 'audit_logs', ['timestamp'])


def downgrade():
    op.drop_table('audit_logs')
    op.drop_table('access_logs')
    op.drop_table('authorized_cards')
    op.drop_table('devices')
    op.drop_table('users')
