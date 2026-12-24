from sqlalchemy import CheckConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.db.models import (
    ApiKey,
    AuditEvent,
    ServiceAccount,
    Tenant,
    TenantPolicy,
)


def test_expected_database_tables() -> None:
    expected = {
        "sentinelgraph.tenants",
        "sentinelgraph.service_accounts",
        "sentinelgraph.api_keys",
        "sentinelgraph.tenant_policies",
        "sentinelgraph.audit_events",
    }

    assert expected == set(Tenant.metadata.tables)


def test_tenant_primary_key() -> None:
    assert list(Tenant.__table__.primary_key.columns.keys()) == ["id"]


def test_tenant_policy_primary_key() -> None:
    assert list(TenantPolicy.__table__.primary_key.columns.keys()) == ["tenant_id"]


def test_api_key_public_identifier_is_unique() -> None:
    column = ApiKey.__table__.columns.public_id

    assert column.unique is True
    assert column.nullable is False


def test_api_key_does_not_store_raw_secret() -> None:
    columns = ApiKey.__table__.columns

    assert "secret_digest" in columns
    assert "pepper_version" in columns
    assert "raw_key" not in columns
    assert "secret" not in columns
    assert "pepper" not in columns


def test_api_key_composite_foreign_key() -> None:
    constraints = ApiKey.__table__.foreign_key_constraints

    ownership = next(
        constraint
        for constraint in constraints
        if constraint.name == "fk_api_keys_service_account_ownership"
    )

    assert list(ownership.column_keys) == [
        "tenant_id",
        "service_account_id",
    ]

    targets = [element.target_fullname for element in ownership.elements]

    assert targets == [
        "sentinelgraph.service_accounts.tenant_id",
        "sentinelgraph.service_accounts.id",
    ]

    assert ownership.ondelete == "RESTRICT"


def test_api_key_digest_length_constraint() -> None:
    constraints = [
        constraint
        for constraint in ApiKey.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    ]

    assert any(
        "octet_length(secret_digest) = 32" in str(constraint.sqltext)
        for constraint in constraints
    )


def test_api_key_expiration_required() -> None:
    columns = ApiKey.__table__.columns

    assert columns.expires_at.nullable is False
    assert columns.revoked_at.nullable is True


def test_audit_event_tenant_index() -> None:
    indexes = AuditEvent.__table__.indexes

    assert any(
        list(index.columns.keys()) == ["tenant_id", "created_at"] for index in indexes
    )


def test_models_compile_for_postgresql() -> None:
    models = (
        Tenant,
        ServiceAccount,
        ApiKey,
        TenantPolicy,
        AuditEvent,
    )

    dialect = postgresql.dialect()

    for model in models:
        ddl = str(CreateTable(model.__table__).compile(dialect=dialect))

        assert "CREATE TABLE sentinelgraph." in ddl
