\set ON_ERROR_STOP on

\getenv auth_password POSTGRES_AUTH_PASSWORD
\getenv manager_password POSTGRES_MANAGER_PASSWORD

BEGIN;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_roles
        WHERE rolname = 'sg_auth'
    ) THEN
        CREATE ROLE sg_auth NOLOGIN;
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM pg_roles
        WHERE rolname = 'sg_manager'
    ) THEN
        CREATE ROLE sg_manager NOLOGIN;
    END IF;
END
$$;

ALTER ROLE sg_auth
    LOGIN
    PASSWORD :'auth_password'
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOINHERIT
    NOREPLICATION
    NOBYPASSRLS;

ALTER ROLE sg_manager
    LOGIN
    PASSWORD :'manager_password'
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOINHERIT
    NOREPLICATION
    NOBYPASSRLS;

GRANT CONNECT ON DATABASE sentinelgraph TO sg_auth;
GRANT CONNECT ON DATABASE sentinelgraph TO sg_manager;

REVOKE CREATE ON SCHEMA sentinelgraph
FROM sg_runtime, sg_auth, sg_manager, PUBLIC;

REVOKE CREATE ON SCHEMA public FROM PUBLIC;
REVOKE CREATE ON SCHEMA public
FROM sg_runtime, sg_auth, sg_manager;

COMMIT;
