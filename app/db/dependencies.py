from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
)

from app.db.engine import DatabaseResources


async def get_session_factory(
    request: Request,
) -> async_sessionmaker[AsyncSession]:
    resources: DatabaseResources | None = getattr(
        request.app.state,
        "database",
        None,
    )

    if resources is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database service unavailable.",
        )

    return resources.session_factory


SessionFactoryDep = Annotated[
    async_sessionmaker[AsyncSession],
    Depends(get_session_factory),
]
