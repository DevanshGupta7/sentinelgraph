from dataclasses import dataclass

from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import Settings


@dataclass(frozen=True, slots=True)
class DatabaseResources:
    engine: AsyncEngine
    session_factory: async_sessionmaker[AsyncSession]


def create_database(config: Settings) -> DatabaseResources:
    if config.DATABASE_URL is None:
        raise RuntimeError("Database URL is not configured.")

    try:
        url = make_url(config.DATABASE_URL.get_secret_value())
    except ArgumentError, ValueError:
        raise RuntimeError("Invalid database URL.") from None

    if url.drivername != "postgresql+psycopg":
        raise RuntimeError("Database URL must use the postgresql+psycopg driver.")

    engine = create_async_engine(
        url,
        pool_size=config.DATABASE_POOL_SIZE,
        max_overflow=config.DATABASE_MAX_OVERFLOW,
        pool_timeout=config.DATABASE_POOL_TIMEOUT,
        pool_pre_ping=True,
        connect_args={
            "connect_timeout": config.DATABASE_CONNECT_TIMEOUT,
        },
        echo=False,
        hide_parameters=True,
    )

    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autobegin=False,
    )

    return DatabaseResources(
        engine=engine,
        session_factory=session_factory,
    )
