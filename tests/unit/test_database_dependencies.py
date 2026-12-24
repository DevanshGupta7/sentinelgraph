import asyncio

import psycopg
from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)


def test_psycopg_binary_implementation_is_available() -> None:
    assert psycopg.pq.__impl__ == "binary"


def test_async_postgresql_engine_can_be_initialized() -> None:
    async def verify_engine() -> None:
        engine = create_async_engine(
            "postgresql+psycopg://example:example@localhost/example",
            pool_size=5,
            max_overflow=0,
            pool_timeout=5,
            connect_args={"connect_timeout": 5},
        )

        try:
            assert engine.dialect.name == "postgresql"
            assert engine.dialect.driver == "psycopg"
            assert engine.dialect.is_async

            session_factory = async_sessionmaker(
                engine,
                expire_on_commit=False,
            )

            assert session_factory is not None
        finally:
            await engine.dispose()

    asyncio.run(verify_engine())
