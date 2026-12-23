import os
from logging.config import fileConfig

from sqlalchemy import create_engine, pool, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError

from alembic import context
from app.db.base import SCHEMA_NAME
from app.db.models import Tenant

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Tenant.metadata


def get_migration_url() -> URL:
    value = os.environ.get("MIGRATION_DATABASE_URL")

    if not value:
        raise RuntimeError("MIGRATION_DATABASE_URL is not configured.")

    try:
        url = make_url(value)
    except ArgumentError, ValueError:
        raise RuntimeError("Invalid migration database URL.") from None

    if url.drivername != "postgresql+psycopg":
        raise RuntimeError("Migration URL must use postgresql+psycopg.")

    if url.username != "sg_migrator":
        raise RuntimeError("Migrations must use the dedicated migration role.")

    return url


def include_name(name, type_, parent_names) -> bool:
    if type_ == "schema":
        return name == SCHEMA_NAME

    return True


def run_migrations_online() -> None:
    engine = create_engine(
        get_migration_url(),
        poolclass=pool.NullPool,
        connect_args={
            "connect_timeout": 5,
            "options": "-csearch_path=pg_catalog",
        },
        echo=False,
        hide_parameters=True,
    )

    try:
        with engine.begin() as connection:
            # Verify the dedicated migration role.
            current_user = connection.scalar(text("SELECT current_user"))

            if current_user != "sg_migrator":
                raise RuntimeError("Unexpected migration database role.")

            # Verify the migration connection's default schema.
            current_schema = connection.scalar(text("SELECT current_schema()"))

            if current_schema != "pg_catalog":
                raise RuntimeError("Unexpected migration connection schema.")

            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                include_schemas=True,
                include_name=include_name,
                version_table="alembic_version",
                version_table_schema=SCHEMA_NAME,
                compare_type=True,
                compare_server_default=True,
            )

            with context.begin_transaction():
                context.run_migrations()

    finally:
        engine.dispose()


if context.is_offline_mode():
    raise RuntimeError("Offline migrations are not enabled.")

run_migrations_online()
