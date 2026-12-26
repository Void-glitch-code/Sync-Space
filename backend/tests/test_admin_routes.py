
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.core.dependencies import get_current_principal
from app.core.permissions import PlatformRole
from app.core.security import Principal
from app.modules.admin.router import router as admin_router


app = FastAPI()
app.include_router(admin_router, prefix="/api/v1")


@pytest.mark.asyncio
async def test_admin_can_access_overview():

    app.dependency_overrides[get_current_principal] = lambda: Principal(
        user_id=uuid4(),
        platform_role=PlatformRole.ADMIN,
    )

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.get("/api/v1/admin/overview")

        assert response.status_code == 200
        assert response.json()["identity"]["platform_role"] == "admin"

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_regular_user_cannot_access_overview():

    app.dependency_overrides[get_current_principal] = lambda: Principal(
        user_id=uuid4(),
        platform_role=PlatformRole.USER,
    )

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.get("/api/v1/admin/overview")

        assert response.status_code == 403

    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_unauthenticated_user_cannot_access_overview():

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        response = await client.get("/api/v1/admin/overview")

    assert response.status_code == 401
