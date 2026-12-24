"""Opt-in PostgreSQL integration tests for SentinelGraph Phase 1 B7.

Run only against the isolated B7 Compose project. Fixtures are synthetic,
committed by sg_manager, and deliberately not deleted by restricted roles.
"""

import os
from dataclasses import dataclass
from uuid import UUID, uuid4

import pytest
from pydantic import SecretStr
from sqlalchemy import create_engine, pool, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import DBAPIError, IntegrityError

from app.core.config import Settings
from app.db.engine import create_database
from app.db.tenant_context import tenant_transaction

pytestmark = [
    pytest.mark.anyio,
    pytest.mark.skipif(
        os.environ.get("SG_RUN_B7") != "1",
        reason="B7 requires the explicitly enabled isolated PostgreSQL environment",
    ),
]

# Only constant, trusted SQL identifiers are used in these statements.
TABLE_COLUMNS = (
    ("tenants", "id"),
    ("service_accounts", "tenant_id"),
    ("api_keys", "tenant_id"),
    ("tenant_policies", "tenant_id"),
    ("audit_events", "tenant_id"),
)

AUDIT_INSERT = text(
    """
    INSERT INTO sentinelgraph.audit_events
        (id, tenant_id, actor_id, event_type)
    VALUES (:id, :tenant_id, 'b7-test', 'security.probe')
    """
)
ACCOUNT_QUERY = text("SELECT tenant_id FROM sentinelgraph.service_accounts")


@dataclass(frozen=True)
class SeededTenants:
    tenant_a: UUID
    tenant_b: UUID
    account_a: UUID
    account_b: UUID
    name_b: str


def require_url(variable: str, username: str) -> URL:
    value = os.environ.get(variable)
    if not value:
        pytest.fail(f"Missing required B7 variable: {variable}")

    url = make_url(value)
    if (
        url.drivername != "postgresql+psycopg"
        or url.username != username
        or url.host != "postgres"
        or url.database != "sentinelgraph"
        or not url.password
    ):
        pytest.fail(f"Unexpected isolated database URL settings: {variable}")
    return url


def sqlstate(error: DBAPIError) -> str | None:
    return getattr(error.orig, "sqlstate", None)


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture(scope="module")
def manager():
    url = require_url("B7_MANAGER_DATABASE_URL", "sg_manager")
    engine = create_engine(
        url,
        poolclass=pool.NullPool,
        connect_args={"connect_timeout": 5},
        hide_parameters=True,
    )
    try:
        with engine.connect() as conn:
            identity = conn.execute(
                text("SELECT current_user, session_user, current_database()")
            ).one()
            assert tuple(identity) == (
                "sg_manager",
                "sg_manager",
                "sentinelgraph",
            )
        yield engine
    finally:
        engine.dispose()


@pytest.fixture(scope="module")
def seeded(manager) -> SeededTenants:
    tenants = SeededTenants(
        tenant_a=uuid4(),
        tenant_b=uuid4(),
        account_a=uuid4(),
        account_b=uuid4(),
        name_b="B7 account B",
    )
    with manager.begin() as conn:
        for tenant, account, account_name in (
            (tenants.tenant_a, tenants.account_a, "B7 account A"),
            (tenants.tenant_b, tenants.account_b, tenants.name_b),
        ):
            conn.execute(
                text(
                    "INSERT INTO sentinelgraph.tenants (id, name) VALUES (:id, :name)"
                ),
                {"id": tenant, "name": f"B7 fixture {tenant}"},
            )
            conn.execute(
                text(
                    "INSERT INTO sentinelgraph.service_accounts "
                    "(id, tenant_id, name) "
                    "VALUES (:id, :tenant_id, :name)"
                ),
                {"id": account, "tenant_id": tenant, "name": account_name},
            )
            conn.execute(
                text(
                    "INSERT INTO sentinelgraph.tenant_policies "
                    "(tenant_id, requests_per_minute, max_concurrent_requests) "
                    "VALUES (:tenant_id, 100, 5)"
                ),
                {"tenant_id": tenant},
            )
            conn.execute(
                text(
                    "INSERT INTO sentinelgraph.api_keys "
                    "(id, tenant_id, service_account_id, public_id, "
                    "secret_digest, pepper_version, expires_at) "
                    "VALUES (:id, :tenant_id, :account, :public_id, "
                    ":digest, 1, now() + interval '1 day')"
                ),
                {
                    "id": uuid4(),
                    "tenant_id": tenant,
                    "account": account,
                    "public_id": f"b7_{uuid4().hex}",
                    "digest": bytes(32),  # Synthetic, never a real credential.
                },
            )
            conn.execute(AUDIT_INSERT, {"id": uuid4(), "tenant_id": tenant})
    return tenants


@pytest.fixture
async def runtime(anyio_backend, seeded):
    url = require_url("B7_RUNTIME_DATABASE_URL", "sg_runtime")
    config = Settings(
        _env_file=None,
        DATABASE_URL=SecretStr(url.render_as_string(hide_password=False)),
        DATABASE_POOL_SIZE=1,
        DATABASE_MAX_OVERFLOW=0,
        DATABASE_POOL_TIMEOUT=5.0,
        DATABASE_CONNECT_TIMEOUT=5,
    )
    db = create_database(config)
    try:
        async with db.session_factory.begin() as session:
            identity = (
                await session.execute(
                    text("SELECT current_user, session_user, current_database()")
                )
            ).one()
            assert tuple(identity) == (
                "sg_runtime",
                "sg_runtime",
                "sentinelgraph",
            )
        yield db
    finally:
        try:
            assert db.engine.pool.checkedout() == 0
        finally:
            await db.engine.dispose()


@pytest.mark.parametrize(("table", "column"), TABLE_COLUMNS)
async def test_tenant_a_and_b_read_isolation(runtime, seeded, table, column):
    query = text(f"SELECT {column} FROM sentinelgraph.{table}")
    explicit_other = text(
        f"SELECT {column} FROM sentinelgraph.{table} WHERE {column} = :other"
    )
    for own, other in (
        (seeded.tenant_a, seeded.tenant_b),
        (seeded.tenant_b, seeded.tenant_a),
    ):
        async with tenant_transaction(runtime.session_factory, own) as session:
            visible = (await session.scalars(query)).all()
            assert visible
            assert set(visible) == {own}
            hidden = (await session.scalars(explicit_other, {"other": other})).all()
            assert hidden == []


@pytest.mark.parametrize(("table", "column"), TABLE_COLUMNS)
async def test_missing_context_denies_reads(runtime, table, column):
    async with runtime.session_factory.begin() as session:
        rows = (
            await session.scalars(text(f"SELECT {column} FROM sentinelgraph.{table}"))
        ).all()
        assert rows == []


async def test_runtime_cannot_update_other_tenant(runtime, seeded):
    # B6 intentionally grants no UPDATE on service_accounts to runtime.
    # This denial proves least privilege, not an UPDATE policy in isolation.
    with pytest.raises(DBAPIError) as failure:
        async with tenant_transaction(
            runtime.session_factory, seeded.tenant_a
        ) as session:
            await session.execute(
                text(
                    "UPDATE sentinelgraph.service_accounts SET name = :name "
                    "WHERE id = :id AND tenant_id = :tenant_id"
                ),
                {
                    "name": "unauthorized B7 change",
                    "id": seeded.account_b,
                    "tenant_id": seeded.tenant_b,
                },
            )
    assert sqlstate(failure.value) == "42501"

    async with tenant_transaction(runtime.session_factory, seeded.tenant_b) as session:
        name = await session.scalar(
            text(
                "SELECT name FROM sentinelgraph.service_accounts "
                "WHERE id = :id AND tenant_id = :tenant_id"
            ),
            {"id": seeded.account_b, "tenant_id": seeded.tenant_b},
        )
        assert name == seeded.name_b


async def test_cross_tenant_audit_insert_rejected(runtime, seeded):
    event_id = uuid4()
    with pytest.raises(DBAPIError) as failure:
        async with tenant_transaction(
            runtime.session_factory, seeded.tenant_a
        ) as session:
            await session.execute(
                AUDIT_INSERT, {"id": event_id, "tenant_id": seeded.tenant_b}
            )
    assert sqlstate(failure.value) == "42501"

    async with tenant_transaction(runtime.session_factory, seeded.tenant_b) as session:
        count = await session.scalar(
            text(
                "SELECT count(*) FROM sentinelgraph.audit_events "
                "WHERE id = :id AND tenant_id = :tenant_id"
            ),
            {"id": event_id, "tenant_id": seeded.tenant_b},
        )
        assert count == 0


async def test_missing_context_denies_write(runtime, seeded):
    with pytest.raises(DBAPIError) as failure:
        async with runtime.session_factory.begin() as session:
            await session.execute(
                AUDIT_INSERT,
                {"id": uuid4(), "tenant_id": seeded.tenant_a},
            )
    assert sqlstate(failure.value) == "42501"


async def test_own_tenant_audit_insert_succeeds(runtime, seeded):
    event_id = uuid4()
    async with tenant_transaction(runtime.session_factory, seeded.tenant_a) as session:
        await session.execute(
            AUDIT_INSERT, {"id": event_id, "tenant_id": seeded.tenant_a}
        )

    # Check durable commit using a new transaction.
    async with tenant_transaction(runtime.session_factory, seeded.tenant_a) as session:
        count = await session.scalar(
            text(
                "SELECT count(*) FROM sentinelgraph.audit_events "
                "WHERE id = :id AND tenant_id = :tenant_id"
            ),
            {"id": event_id, "tenant_id": seeded.tenant_a},
        )
        assert count == 1


def test_mismatched_key_ownership_rejected(manager, seeded):
    # The management role is authorized to issue keys, so the composite FK
    # (not a lack of INSERT permission) must reject inconsistent ownership.
    with pytest.raises(IntegrityError) as failure, manager.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO sentinelgraph.api_keys "
                "(id, tenant_id, service_account_id, public_id, "
                "secret_digest, pepper_version, expires_at) "
                "VALUES (:id, :tenant, :account, :public_id, "
                ":digest, 1, now() + interval '1 day')"
            ),
            {
                "id": uuid4(),
                "tenant": seeded.tenant_a,
                "account": seeded.account_b,
                "public_id": f"b7_{uuid4().hex}",
                "digest": bytes(32),
            },
        )
    assert sqlstate(failure.value) == "23503"


async def test_pool_reuse_and_rollback_clear_context(runtime, seeded):
    class RollbackProbe(Exception):
        pass

    async def assert_no_context(session, expected_pid):
        assert await session.scalar(text("SELECT pg_backend_pid()")) == expected_pid
        value = await session.scalar(
            text("SELECT current_setting('sentinelgraph.tenant_id', true)")
        )
        assert value in (None, "")
        assert (await session.scalars(ACCOUNT_QUERY)).all() == []

    async with tenant_transaction(runtime.session_factory, seeded.tenant_a) as session:
        pid = await session.scalar(text("SELECT pg_backend_pid()"))
        assert (await session.scalars(ACCOUNT_QUERY)).all() == [seeded.tenant_a]

    async with runtime.session_factory.begin() as session:
        await assert_no_context(session, pid)

    async with tenant_transaction(runtime.session_factory, seeded.tenant_b) as session:
        assert await session.scalar(text("SELECT pg_backend_pid()")) == pid
        assert (await session.scalars(ACCOUNT_QUERY)).all() == [seeded.tenant_b]

    rolled_back_event = uuid4()
    with pytest.raises(RollbackProbe):
        async with tenant_transaction(
            runtime.session_factory, seeded.tenant_a
        ) as session:
            assert await session.scalar(text("SELECT pg_backend_pid()")) == pid
            await session.execute(
                AUDIT_INSERT,
                {"id": rolled_back_event, "tenant_id": seeded.tenant_a},
            )
            raise RollbackProbe()

    async with runtime.session_factory.begin() as session:
        await assert_no_context(session, pid)

    async with tenant_transaction(runtime.session_factory, seeded.tenant_a) as session:
        assert await session.scalar(text("SELECT pg_backend_pid()")) == pid
        count = await session.scalar(
            text(
                "SELECT count(*) FROM sentinelgraph.audit_events "
                "WHERE id = :id AND tenant_id = :tenant_id"
            ),
            {"id": rolled_back_event, "tenant_id": seeded.tenant_a},
        )
        assert count == 0

    assert runtime.engine.pool.checkedout() == 0


@pytest.mark.parametrize(
    "statement",
    (
        "ALTER TABLE sentinelgraph.service_accounts DISABLE ROW LEVEL SECURITY",
        "ALTER TABLE sentinelgraph.service_accounts NO FORCE ROW LEVEL SECURITY",
        "SET ROLE sg_migrator",
        "SET ROLE sg_admin",
        "SET ROLE sg_manager",
    ),
)
async def test_runtime_cannot_disable_or_bypass_rls(runtime, seeded, statement):
    with pytest.raises(DBAPIError) as failure:
        async with tenant_transaction(
            runtime.session_factory, seeded.tenant_a
        ) as session:
            await session.execute(text(statement))

    assert sqlstate(failure.value) == "42501"


async def test_row_security_off_does_not_bypass_rls(runtime, seeded):
    with pytest.raises(DBAPIError) as failure:
        async with tenant_transaction(
            runtime.session_factory, seeded.tenant_a
        ) as session:
            await session.execute(text("SET LOCAL row_security = off"))
            await session.execute(ACCOUNT_QUERY)
    assert sqlstate(failure.value) == "42501"


async def test_runtime_role_and_all_table_security_flags(runtime):
    async with runtime.session_factory.begin() as session:
        attrs = (
            await session.execute(
                text(
                    "SELECT rolsuper, rolbypassrls, rolcreaterole, "
                    "rolcreatedb, rolreplication FROM pg_roles "
                    "WHERE rolname = current_user"
                )
            )
        ).one()
        assert not any(attrs)

        rows = (
            await session.execute(
                text(
                    """
                    SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity,
                           pg_get_userbyid(c.relowner)
                    FROM pg_class c
                    JOIN pg_namespace n ON n.oid = c.relnamespace
                    WHERE n.nspname = 'sentinelgraph' AND c.relkind = 'r'
                    """
                )
            )
        ).all()
        business_tables = {name for name, _ in TABLE_COLUMNS}
        security = {
            name: (enabled, forced, owner)
            for name, enabled, forced, owner in rows
            if name in business_tables
        }
        assert set(security) == business_tables
        assert all(
            enabled and forced and owner == "sg_migrator"
            for enabled, forced, owner in security.values()
        )
