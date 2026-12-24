from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
)


async def set_tenant_context(
    session: AsyncSession,
    tenant_id: UUID,
) -> None:
    if not isinstance(tenant_id, UUID):
        raise TypeError("Tenant context requires a UUID.")

    if not session.in_transaction():
        raise RuntimeError("Tenant context requires an active transaction.")

    await session.execute(
        text(
            """
            SELECT pg_catalog.set_config(
                'sentinelgraph.tenant_id',
                :tenant_id,
                true
            )
            """
        ),
        {"tenant_id": str(tenant_id)},
    )


@asynccontextmanager
async def tenant_transaction(
    session_factory: async_sessionmaker[AsyncSession],
    tenant_id: UUID,
) -> AsyncGenerator[AsyncSession, None]:
    async with session_factory.begin() as session:
        await set_tenant_context(session, tenant_id)

        yield session
