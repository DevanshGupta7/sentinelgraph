import asyncio

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession

from app.core.config import Settings
from app.db.engine import create_database


def database_config(**overrides) -> Settings:
    values = {
        "DATABASE_URL": (
            "postgresql+psycopg://test_user:example_only@localhost:5432/test_database"
        ),
        "DATABASE_POOL_SIZE": 3,
        "DATABASE_MAX_OVERFLOW": 0,
        "DATABASE_POOL_TIMEOUT": 1.0,
        "DATABASE_CONNECT_TIMEOUT": 2,
    }
    values.update(overrides)

    return Settings(_env_file=None, **values)


def test_missing_database_url() -> None:
    config = database_config(DATABASE_URL=None)

    with pytest.raises(RuntimeError, match="not configured"):
        create_database(config)


def test_invalid_database_url() -> None:
    config = database_config(DATABASE_URL="invalid-url")

    with pytest.raises(RuntimeError, match="Invalid database URL"):
        create_database(config)


def test_unsupported_driver() -> None:
    config = database_config(DATABASE_URL="sqlite+aiosqlite:///test.db")

    with pytest.raises(RuntimeError, match="postgresql"):
        create_database(config)


def test_engine_and_session_factory() -> None:
    async def verify() -> None:
        resources = create_database(database_config())

        try:
            assert isinstance(resources.engine, AsyncEngine)
            assert resources.engine.pool.size() == 3
            assert resources.engine.pool.timeout() == 1.0
            assert resources.engine.sync_engine.hide_parameters is True

            async with (
                resources.session_factory() as first,
                resources.session_factory() as second,
            ):
                assert isinstance(first, AsyncSession)
                assert isinstance(second, AsyncSession)
                assert first is not second

                assert first.sync_session.autobegin is False
                assert first.sync_session.expire_on_commit is False

        finally:
            await resources.engine.dispose()

    asyncio.run(verify())
