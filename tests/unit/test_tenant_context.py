import asyncio
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from app.db.tenant_context import (
    set_tenant_context,
    tenant_transaction,
)


def test_set_tenant_context_requires_transaction() -> None:
    session = MagicMock()
    session.in_transaction.return_value = False

    with pytest.raises(RuntimeError, match="active transaction"):
        asyncio.run(set_tenant_context(session, uuid4()))


def test_invalid_tenant_id_rejected() -> None:
    session = MagicMock()
    session.in_transaction.return_value = True

    with pytest.raises(TypeError, match="requires a UUID"):
        asyncio.run(set_tenant_context(session, "invalid"))


def test_tenant_context_uses_bound_parameters() -> None:
    tenant_id = uuid4()

    session = MagicMock()
    session.in_transaction.return_value = True
    session.execute = AsyncMock()

    asyncio.run(set_tenant_context(session, tenant_id))

    session.execute.assert_awaited_once()

    args = session.execute.await_args.args

    assert "set_config" in str(args[0])
    assert ":tenant_id" in str(args[0])
    assert args[1] == {"tenant_id": str(tenant_id)}


def test_tenant_transaction() -> None:
    async def verify() -> None:
        session = MagicMock()
        session.in_transaction.return_value = True
        session.execute = AsyncMock()

        factory = MagicMock()

        transaction = factory.begin.return_value
        transaction.__aenter__ = AsyncMock(return_value=session)
        transaction.__aexit__ = AsyncMock(return_value=False)

        async with tenant_transaction(
            factory,
            uuid4(),
        ) as result:
            assert result is session

        factory.begin.assert_called_once()
        session.execute.assert_awaited_once()
        transaction.__aexit__.assert_awaited_once()

    asyncio.run(verify())
