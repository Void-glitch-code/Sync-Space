from fastapi import FastAPI

from app.modules.admin.router import router as admin_router

app = FastAPI(title="SyncSpace API")

app.include_router(admin_router, prefix="/api/v1")