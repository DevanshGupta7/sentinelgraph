"""enforce tenant row level security and restricted database access

Revision ID: d85604afac35
Revises: 47555dc3a6c7
Create Date: 2026-12-24 06:31:03.475300

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d85604afac35"
down_revision: Union[str, Sequence[str], None] = "47555dc3a6c7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


TABLES = (
    "tenants",
    "service_accounts",
    "api_keys",
    "tenant_policies",
    "audit_events",
)

TENANT_CONTEXT = (
    "NULLIF(pg_catalog.current_setting('sentinelgraph.tenant_id', true), '')::uuid"
)


def create_rls_policies() -> None:
    for table in TABLES:
        tenant_column = "id" if table == "tenants" else "tenant_id"

        predicate = f"{tenant_column} = {TENANT_CONTEXT}"

        op.execute(
            f"""
            ALTER TABLE sentinelgraph.{table}
            ENABLE ROW LEVEL SECURITY
            """
        )

        op.execute(
            f"""
            ALTER TABLE sentinelgraph.{table}
            FORCE ROW LEVEL SECURITY
            """
        )

        op.execute(
            f"""
            CREATE POLICY tenant_runtime_isolation
            ON sentinelgraph.{table}
            FOR ALL
            TO sg_runtime
            USING ({predicate})
            WITH CHECK ({predicate})
            """
        )

        op.execute(
            f"""
            CREATE POLICY controlled_management_access
            ON sentinelgraph.{table}
            FOR ALL
            TO sg_manager
            USING (true)
            WITH CHECK (true)
            """
        )

        op.execute(
            f"""
            CREATE POLICY migration_owner_read_access
            ON sentinelgraph.{table}
            FOR SELECT
            TO sg_migrator
            USING (true)
            """
        )


def apply_role_permissions() -> None:
    op.execute(
        """
        GRANT USAGE ON SCHEMA sentinelgraph
        TO sg_runtime, sg_auth, sg_manager
        """
    )

    for table in TABLES:
        op.execute(
            f"""
            REVOKE ALL PRIVILEGES
            ON TABLE sentinelgraph.{table}
            FROM PUBLIC, sg_runtime, sg_auth, sg_manager
            """
        )

    op.execute(
        """
        REVOKE ALL PRIVILEGES
        ON TABLE sentinelgraph.alembic_version
        FROM PUBLIC, sg_runtime, sg_auth, sg_manager
        """
    )

    # Gateway: read tenant identity and policy information.
    op.execute(
        """
        GRANT SELECT
        ON TABLE
            sentinelgraph.tenants,
            sentinelgraph.service_accounts,
            sentinelgraph.tenant_policies
        TO sg_runtime
        """
    )

    # Gateway: read non-secret API-key metadata only.
    op.execute(
        """
        GRANT SELECT (
            id,
            tenant_id,
            service_account_id,
            public_id,
            scopes,
            created_at,
            expires_at,
            revoked_at
        )
        ON TABLE sentinelgraph.api_keys
        TO sg_runtime
        """
    )

    # Gateway: append audit records.
    op.execute(
        """
        GRANT SELECT, INSERT
        ON TABLE sentinelgraph.audit_events
        TO sg_runtime
        """
    )

    # Management: create and inspect tenant identities.
    op.execute(
        """
        GRANT SELECT, INSERT
        ON TABLE
            sentinelgraph.tenants,
            sentinelgraph.service_accounts,
            sentinelgraph.tenant_policies
        TO sg_manager
        """
    )

    op.execute(
        """
        GRANT UPDATE (name, status)
        ON TABLE sentinelgraph.tenants
        TO sg_manager
        """
    )

    op.execute(
        """
        GRANT UPDATE (name, status, scopes)
        ON TABLE sentinelgraph.service_accounts
        TO sg_manager
        """
    )

    op.execute(
        """
        GRANT UPDATE (
            requests_per_minute,
            max_concurrent_requests,
            allowed_models,
            version,
            updated_at
        )
        ON TABLE sentinelgraph.tenant_policies
        TO sg_manager
        """
    )

    # Management: issue new keys but not read stored digests.
    op.execute(
        """
        GRANT INSERT
        ON TABLE sentinelgraph.api_keys
        TO sg_manager
        """
    )

    op.execute(
        """
        GRANT SELECT (
            id,
            tenant_id,
            service_account_id,
            public_id,
            scopes,
            pepper_version,
            created_at,
            expires_at,
            revoked_at
        )
        ON TABLE sentinelgraph.api_keys
        TO sg_manager
        """
    )

    # Credentials are revoked rather than overwritten.
    op.execute(
        """
        GRANT UPDATE (revoked_at)
        ON TABLE sentinelgraph.api_keys
        TO sg_manager
        """
    )

    # Management audit logging is append-only.
    op.execute(
        """
        GRANT SELECT, INSERT
        ON TABLE sentinelgraph.audit_events
        TO sg_manager
        """
    )


def create_authentication_lookup() -> None:
    op.execute(
        """
        CREATE FUNCTION sentinelgraph.lookup_api_key(
            p_public_id text
        )
        RETURNS TABLE (
            api_key_id uuid,
            tenant_id uuid,
            service_account_id uuid,
            public_id varchar,
            secret_digest bytea,
            pepper_version integer,
            key_scopes varchar[],
            account_scopes varchar[],
            tenant_status varchar,
            account_status varchar,
            expires_at timestamptz,
            revoked_at timestamptz
        )
        LANGUAGE sql
        STABLE
        SECURITY DEFINER
        SET search_path = pg_catalog, pg_temp
        AS $function$
            SELECT
                k.id,
                k.tenant_id,
                k.service_account_id,
                k.public_id,
                k.secret_digest,
                k.pepper_version,
                k.scopes,
                a.scopes,
                t.status,
                a.status,
                k.expires_at,
                k.revoked_at
            FROM sentinelgraph.api_keys AS k
            JOIN sentinelgraph.service_accounts AS a
                ON a.id = k.service_account_id
                AND a.tenant_id = k.tenant_id
            JOIN sentinelgraph.tenants AS t
                ON t.id = k.tenant_id
            WHERE k.public_id = p_public_id
        $function$
        """
    )

    op.execute(
        """
        REVOKE ALL PRIVILEGES
        ON FUNCTION sentinelgraph.lookup_api_key(text)
        FROM PUBLIC, sg_runtime, sg_manager
        """
    )

    op.execute(
        """
        GRANT EXECUTE
        ON FUNCTION sentinelgraph.lookup_api_key(text)
        TO sg_auth
        """
    )


def upgrade() -> None:
    apply_role_permissions()
    create_rls_policies()
    create_authentication_lookup()


def downgrade() -> None:
    op.execute(
        """
        DROP FUNCTION
        sentinelgraph.lookup_api_key(text)
        """
    )

    for table in reversed(TABLES):
        op.execute(
            f"""
            REVOKE ALL PRIVILEGES
            ON TABLE sentinelgraph.{table}
            FROM sg_runtime, sg_auth, sg_manager
            """
        )

        op.execute(
            f"""
            DROP POLICY tenant_runtime_isolation
            ON sentinelgraph.{table}
            """
        )

        op.execute(
            f"""
            DROP POLICY controlled_management_access
            ON sentinelgraph.{table}
            """
        )

        op.execute(
            f"""
            DROP POLICY migration_owner_read_access
            ON sentinelgraph.{table}
            """
        )

        op.execute(
            f"""
            ALTER TABLE sentinelgraph.{table}
            NO FORCE ROW LEVEL SECURITY
            """
        )

        op.execute(
            f"""
            ALTER TABLE sentinelgraph.{table}
            DISABLE ROW LEVEL SECURITY
            """
        )

    # Explicitly revoke column-level grants for clarity.
    op.execute(
        """
        REVOKE SELECT (
            id,
            tenant_id,
            service_account_id,
            public_id,
            scopes,
            pepper_version,
            created_at,
            expires_at,
            revoked_at
        )
        ON TABLE sentinelgraph.api_keys
        FROM sg_runtime, sg_manager
        """
    )

    op.execute(
        """
        REVOKE UPDATE (revoked_at)
        ON TABLE sentinelgraph.api_keys
        FROM sg_manager
        """
    )

    op.execute(
        """
        REVOKE UPDATE (name, status)
        ON TABLE sentinelgraph.tenants
        FROM sg_manager
        """
    )

    op.execute(
        """
        REVOKE UPDATE (name, status, scopes)
        ON TABLE sentinelgraph.service_accounts
        FROM sg_manager
        """
    )

    op.execute(
        """
        REVOKE UPDATE (
            requests_per_minute,
            max_concurrent_requests,
            allowed_models,
            version,
            updated_at
        )
        ON TABLE sentinelgraph.tenant_policies
        FROM sg_manager
        """
    )

    op.execute(
        """
        REVOKE USAGE ON SCHEMA sentinelgraph
        FROM sg_auth, sg_manager
        """
    )
