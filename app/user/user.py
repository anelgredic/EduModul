from fastapi import APIRouter, HTTPException
from starlette import status

from app.auth.services.auth import get_user_by_id
from app.user.schemas.user import UserProfileResponse
from app.utilities.dependencies import user_dependency, db_dependency

router = APIRouter(
    prefix="/users",
    tags=["users"]
)



@router.get("/profile", response_model=UserProfileResponse, status_code=status.HTTP_200_OK)
async def read_profile(user: user_dependency, db: db_dependency):
    user = get_user_by_id(user['id'], db)
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    return user
