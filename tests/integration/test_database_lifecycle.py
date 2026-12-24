from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.db.dependencies import SessionFactoryDep
from app.main import create_app


def test_lifespan_without_database() -> None:
    config = Settings(
        _env_file=None,
        DATABASE_URL=None,
    )

    app = create_app(config)

    @app.get("/test-database-dependency")
    async def check_database(
        session_factory: SessionFactoryDep,
    ):
        return {"available": session_factory is not None}

    with TestClient(app) as client:
        assert app.state.database is None
        assert client.get("/health").status_code == 200

        response = client.get("/test-database-dependency")

        assert response.status_code == 503
        assert response.json() == {"detail": "Database service unavailable."}


def test_lifespan_with_database() -> None:
    config = Settings(
        _env_file=None,
        DATABASE_URL=(
            "postgresql+psycopg://test_user:example_only@localhost:5432/test_database"
        ),
    )

    app = create_app(config)

    @app.get("/test-database-dependency")
    async def check_database(
        session_factory: SessionFactoryDep,
    ):
        return {"available": session_factory is not None}

    with patch(
        "sqlalchemy.ext.asyncio.AsyncEngine.dispose",
        new_callable=AsyncMock,
    ) as dispose:
        with TestClient(app) as client:
            assert app.state.database is not None

            response = client.get("/test-database-dependency")
            assert response.status_code == 200
            assert response.json() == {"available": True}

            dispose.assert_not_awaited()

        assert app.state.database is None
        dispose.assert_awaited_once()


def test_invalid_configuration_fails_startup() -> None:
    config = Settings(
        _env_file=None,
        DATABASE_URL="invalid-url",
    )

    app = create_app(config)

    with (
        pytest.raises(RuntimeError, match="Invalid database URL"),
        TestClient(app),
    ):
        pass
