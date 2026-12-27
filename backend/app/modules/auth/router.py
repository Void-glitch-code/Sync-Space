
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.modules.auth.schemas import RegisterRequest, RegisterResponse
from app.modules.auth.service import register_user


router = APIRouter(prefix="/auth", tags=["Authentication"])



@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    payload: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    try:
        user = await register_user(
            db=db,
            email=str(payload.email),
            password=payload.password,
            username=payload.username,
            display_name=payload.display_name,
        )

        # Capture values before committing.
        response = RegisterResponse(
            id=user.id,
            email=user.email,
            username=payload.username.strip(),
            display_name=payload.display_name.strip(),
        )

        await db.commit()

        return response

    except ValueError as exc:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
