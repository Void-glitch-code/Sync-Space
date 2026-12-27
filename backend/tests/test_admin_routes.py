
from uuid import uuid4

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.core.dependencies import get_current_principal
from app.core.permissions import PlatformRole
from app.core.security import Principal
from app.database.session import get_db
from app.modules.admin.router import router as admin_router


app = FastAPI()
app.include_router(admin_router, prefix="/api/v1")


class MockRow:
    total_users = 0
    active_users = 0
    suspended_users = 0
    verified_users = 0
    unverified_users = 0
    new_users_30d = 0


class MockResult:
    def one(self):
        return MockRow()


class MockDatabase:
    async def execute(self, statement):
        return MockResult()


async def override_get_db():
    yield MockDatabase()


@pytest.mark.asyncio
async def test_admin_can_access_overview():
    app.dependency_overrides[get_current_principal] = lambda: Principal(
        user_id=uuid4(),
        platform_role=PlatformRole.ADMIN,
    )
    app.dependency_overrides[get_db] = override_get_db

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            response = await client.get("/api/v1/admin/overview")

        assert response.status_code == 200

        data = response.json()

        assert data["identity"]["platform_role"] == "admin"
        assert data["stats"]["total_users"] == 0
        assert data["stats"]["active_users"] == 0
        assert data["stats"]["suspended_users"] == 0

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
