
#!/usr/bin/env bash

set -Eeuo pipefail

: "${POSTGRES_DB:?Database name is required}"
: "${POSTGRES_USER:?Administrator username is required}"
: "${POSTGRES_PASSWORD:?Administrator password is required}"

: "${POSTGRES_MIGRATOR_USER:?Migrator username is required}"
: "${POSTGRES_MIGRATOR_PASSWORD:?Migrator password is required}"

: "${POSTGRES_RUNTIME_USER:?Runtime username is required}"
: "${POSTGRES_RUNTIME_PASSWORD:?Runtime password is required}"

: "${POSTGRES_AUTH_USER:?Authentication username is required}"
: "${POSTGRES_AUTH_PASSWORD:?Authentication password is required}"

: "${POSTGRES_MANAGER_USER:?Manager username is required}"
: "${POSTGRES_MANAGER_PASSWORD:?Manager password is required}"

# Enforce the role identities required by the Alembic migrations.
if [[ "$POSTGRES_MIGRATOR_USER" != "sg_migrator" ]] ||
   [[ "$POSTGRES_RUNTIME_USER" != "sg_runtime" ]] ||
   [[ "$POSTGRES_AUTH_USER" != "sg_auth" ]] ||
   [[ "$POSTGRES_MANAGER_USER" != "sg_manager" ]]; then
    echo "ERROR: Database role names must match migration requirements." >&2
    exit 1
fi

roles=(
    "$POSTGRES_USER"
    "$POSTGRES_MIGRATOR_USER"
    "$POSTGRES_RUNTIME_USER"
    "$POSTGRES_AUTH_USER"
    "$POSTGRES_MANAGER_USER"
)

passwords=(
    "$POSTGRES_PASSWORD"
    "$POSTGRES_MIGRATOR_PASSWORD"
    "$POSTGRES_RUNTIME_PASSWORD"
    "$POSTGRES_AUTH_PASSWORD"
    "$POSTGRES_MANAGER_PASSWORD"
)

# Enforce distinct database identities.
for ((i = 0; i < ${#roles[@]}; i++)); do
    for ((j = i + 1; j < ${#roles[@]}; j++)); do
        if [[ "${roles[i]}" == "${roles[j]}" ]]; then
            echo "ERROR: Database roles must be distinct." >&2
            exit 1
        fi
    done
done

# Reject placeholders and duplicate passwords.
for ((i = 0; i < ${#passwords[@]}; i++)); do
    if [[ "${passwords[i]}" == REPLACE_WITH_* ]]; then
        echo "ERROR: Replace all database password placeholders." >&2
        exit 1
    fi

    for ((j = i + 1; j < ${#passwords[@]}; j++)); do
        if [[ "${passwords[i]}" == "${passwords[j]}" ]]; then
            echo "ERROR: Database passwords must differ." >&2
            exit 1
        fi
    done
done

psql \
    --no-psqlrc \
    --username "$POSTGRES_USER" \
    --dbname "$POSTGRES_DB" \
    --set ON_ERROR_STOP=1 \
    <<'SQL'

\getenv db_name POSTGRES_DB

\getenv migrator_user POSTGRES_MIGRATOR_USER
\getenv migrator_password POSTGRES_MIGRATOR_PASSWORD

\getenv runtime_user POSTGRES_RUNTIME_USER
\getenv runtime_password POSTGRES_RUNTIME_PASSWORD

\getenv auth_user POSTGRES_AUTH_USER
\getenv auth_password POSTGRES_AUTH_PASSWORD

\getenv manager_user POSTGRES_MANAGER_USER
\getenv manager_password POSTGRES_MANAGER_PASSWORD

BEGIN;

SET LOCAL password_encryption = 'scram-sha-256';

CREATE ROLE :"migrator_user"
    WITH LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOREPLICATION
    NOBYPASSRLS
    PASSWORD :'migrator_password';

CREATE ROLE :"runtime_user"
    WITH LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOREPLICATION
    NOBYPASSRLS
    PASSWORD :'runtime_password';

CREATE ROLE :"auth_user"
    WITH LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOREPLICATION
    NOBYPASSRLS
    PASSWORD :'auth_password';

CREATE ROLE :"manager_user"
    WITH LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOREPLICATION
    NOBYPASSRLS
    PASSWORD :'manager_password';

REVOKE ALL ON DATABASE :"db_name" FROM PUBLIC;

GRANT CONNECT ON DATABASE :"db_name"
    TO :"migrator_user",
       :"runtime_user",
       :"auth_user",
       :"manager_user";

REVOKE ALL ON SCHEMA public FROM PUBLIC;

CREATE SCHEMA sentinelgraph
    AUTHORIZATION :"migrator_user";

GRANT USAGE ON SCHEMA sentinelgraph
    TO :"runtime_user";

ALTER ROLE :"migrator_user"
    IN DATABASE :"db_name"
    SET search_path TO sentinelgraph;

ALTER ROLE :"runtime_user"
    IN DATABASE :"db_name"
    SET search_path TO sentinelgraph;

ALTER ROLE :"auth_user"
    IN DATABASE :"db_name"
    SET search_path TO sentinelgraph;

ALTER ROLE :"manager_user"
    IN DATABASE :"db_name"
    SET search_path TO sentinelgraph;

COMMIT;

SQL

echo "PASS: PostgreSQL roles and application schema initialized."
