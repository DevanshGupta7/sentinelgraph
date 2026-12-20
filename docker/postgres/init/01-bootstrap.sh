#!/usr/bin/env bash

set -Eeuo pipefail

: "${POSTGRES_DB:?Database name is required}"
: "${POSTGRES_USER:?Administrator username is required}"

: "${POSTGRES_MIGRATOR_USER:?Migrator username is required}"
: "${POSTGRES_MIGRATOR_PASSWORD:?Migrator password is required}"

: "${POSTGRES_RUNTIME_USER:?Runtime username is required}"
: "${POSTGRES_RUNTIME_PASSWORD:?Runtime password is required}"

# Reject accidental role reuse.
if [[ "$POSTGRES_USER" == "$POSTGRES_MIGRATOR_USER" ]] ||
   [[ "$POSTGRES_USER" == "$POSTGRES_RUNTIME_USER" ]] ||
   [[ "$POSTGRES_MIGRATOR_USER" == "$POSTGRES_RUNTIME_USER" ]]; then
    echo "ERROR: Administrator, migrator and runtime roles must differ." >&2
    exit 1
fi

# Reject example placeholders.
if [[ "$POSTGRES_PASSWORD" == REPLACE_WITH_* ]] ||
   [[ "$POSTGRES_MIGRATOR_PASSWORD" == REPLACE_WITH_* ]] ||
   [[ "$POSTGRES_RUNTIME_PASSWORD" == REPLACE_WITH_* ]]; then
    echo "ERROR: Replace all database password placeholders." >&2
    exit 1
fi

if [[ "$POSTGRES_PASSWORD" == "$POSTGRES_MIGRATOR_PASSWORD" ]] ||
   [[ "$POSTGRES_PASSWORD" == "$POSTGRES_RUNTIME_PASSWORD" ]] ||
   [[ "$POSTGRES_MIGRATOR_PASSWORD" == "$POSTGRES_RUNTIME_PASSWORD" ]]; then
    echo "ERROR: Database passwords must differ." >&2
    exit 1
fi

psql \
    --username "$POSTGRES_USER" \
    --dbname "$POSTGRES_DB" \
    --set ON_ERROR_STOP=1 \
    <<'SQL'

\getenv db_name POSTGRES_DB

\getenv migrator_user POSTGRES_MIGRATOR_USER
\getenv migrator_password POSTGRES_MIGRATOR_PASSWORD

\getenv runtime_user POSTGRES_RUNTIME_USER
\getenv runtime_password POSTGRES_RUNTIME_PASSWORD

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

REVOKE ALL ON DATABASE :"db_name" FROM PUBLIC;

GRANT CONNECT ON DATABASE :"db_name"
    TO :"migrator_user", :"runtime_user";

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

COMMIT;

SQL

echo "PASS: PostgreSQL roles and application schema initialized."
