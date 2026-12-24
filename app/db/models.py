from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    LargeBinary,
    String,
    UniqueConstraint,
    Uuid,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import SCHEMA_NAME, Base


class Tenant(Base):
    __tablename__ = "tenants"

    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'suspended')",
            name="valid_status",
        ),
        CheckConstraint(
            "char_length(btrim(name)) > 0",
            name="nonempty_name",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(16),
        nullable=False,
        server_default=text("'active'"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class ServiceAccount(Base):
    __tablename__ = "service_accounts"

    __table_args__ = (
        UniqueConstraint(
            "tenant_id",
            "id",
            name="uq_service_accounts_tenant_id_id",
        ),
        CheckConstraint(
            "status IN ('active', 'disabled')",
            name="valid_status",
        ),
        CheckConstraint(
            "char_length(btrim(name)) > 0",
            name="nonempty_name",
        ),
        CheckConstraint(
            "cardinality(scopes) <= 128",
            name="scope_count",
        ),
        CheckConstraint(
            "array_position(scopes, NULL) IS NULL",
            name="no_null_scopes",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    tenant_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            f"{SCHEMA_NAME}.tenants.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(16),
        nullable=False,
        server_default=text("'active'"),
    )

    scopes: Mapped[list[str]] = mapped_column(
        ARRAY(String(64)),
        nullable=False,
        server_default=text("'{}'"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


class ApiKey(Base):
    __tablename__ = "api_keys"

    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "service_account_id"],
            [
                f"{SCHEMA_NAME}.service_accounts.tenant_id",
                f"{SCHEMA_NAME}.service_accounts.id",
            ],
            name="fk_api_keys_service_account_ownership",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "char_length(btrim(public_id)) > 0",
            name="nonempty_public_id",
        ),
        CheckConstraint(
            "octet_length(secret_digest) = 32",
            name="digest_length",
        ),
        CheckConstraint(
            "pepper_version > 0",
            name="positive_pepper_version",
        ),
        CheckConstraint(
            "cardinality(scopes) <= 128",
            name="scope_count",
        ),
        CheckConstraint(
            "array_position(scopes, NULL) IS NULL",
            name="no_null_scopes",
        ),
        CheckConstraint(
            "expires_at > created_at",
            name="valid_expiration",
        ),
        CheckConstraint(
            "revoked_at IS NULL OR revoked_at >= created_at",
            name="valid_revocation",
        ),
        Index(
            "ix_api_keys_tenant_service_account",
            "tenant_id",
            "service_account_id",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    tenant_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            f"{SCHEMA_NAME}.tenants.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    service_account_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
    )

    public_id: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        unique=True,
    )

    secret_digest: Mapped[bytes] = mapped_column(
        LargeBinary,
        nullable=False,
    )

    pepper_version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    scopes: Mapped[list[str]] = mapped_column(
        ARRAY(String(64)),
        nullable=False,
        server_default=text("'{}'"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )


class TenantPolicy(Base):
    __tablename__ = "tenant_policies"

    __table_args__ = (
        CheckConstraint(
            "requests_per_minute BETWEEN 1 AND 1000000",
            name="valid_request_limit",
        ),
        CheckConstraint(
            "max_concurrent_requests BETWEEN 1 AND 10000",
            name="valid_concurrency_limit",
        ),
        CheckConstraint(
            "cardinality(allowed_models) <= 128",
            name="allowed_model_count",
        ),
        CheckConstraint(
            "array_position(allowed_models, NULL) IS NULL",
            name="no_null_models",
        ),
        CheckConstraint(
            "version > 0",
            name="positive_version",
        ),
    )

    tenant_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            f"{SCHEMA_NAME}.tenants.id",
            ondelete="RESTRICT",
        ),
        primary_key=True,
    )

    requests_per_minute: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    max_concurrent_requests: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    allowed_models: Mapped[list[str]] = mapped_column(
        ARRAY(String(128)),
        nullable=False,
        server_default=text("'{}'"),
    )

    version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default=text("1"),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class AuditEvent(Base):
    __tablename__ = "audit_events"

    __table_args__ = (
        CheckConstraint(
            "char_length(btrim(actor_id)) > 0",
            name="nonempty_actor_id",
        ),
        CheckConstraint(
            "char_length(btrim(event_type)) > 0",
            name="nonempty_event_type",
        ),
        Index(
            "ix_audit_events_tenant_created_at",
            "tenant_id",
            "created_at",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    tenant_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            f"{SCHEMA_NAME}.tenants.id",
            ondelete="RESTRICT",
        ),
        nullable=False,
    )

    actor_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    event_type: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
