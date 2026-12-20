from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import Settings
from app.db.engine import create_database


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    config: Settings = app.state.config

    app.state.database = None

    if config.DATABASE_URL is None:
        yield
        return

    resources = create_database(config)
    app.state.database = resources

    try:
        yield
    finally:
        app.state.database = None
        await resources.engine.dispose()
