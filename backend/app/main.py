
from fastapi import FastAPI

from app.modules.admin.router import router as admin_router
from app.modules.auth.router import router as auth_router


app = FastAPI(title="SyncSpace API")

app.include_router(auth_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")
