from fastapi import FastAPI

from app.api.routes import expensive, health, search
from app.core.config import Settings, settings
from app.core.logging import setup_logging
from app.db.lifecycle import lifespan
from app.middleware.request_logging import RequestLoggingMiddleware


def create_app(config: Settings | None = None) -> FastAPI:
    if config is None:
        config = settings

    setup_logging()

    app = FastAPI(
        title=config.APP_NAME,
        description=config.APP_DESCRIPTION,
        version=config.APP_VERSION,
        lifespan=lifespan,
    )

    app.state.config = config

    app.add_middleware(RequestLoggingMiddleware)

    app.include_router(health.router)
    app.include_router(search.router)
    app.include_router(expensive.router)

    return app


app = create_app()
