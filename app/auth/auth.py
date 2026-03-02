from datetime import timedelta
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import APIRouter, Depends, HTTPException
from starlette import status
from app.auth.services.auth import authenticate_user, get_user_by_email, get_user_by_username, get_user_by_id
from app.config.settings import settings
from app.user.models.user import User
from app.auth.schemas.auth import CreateUserRequest, ReadMeResponse
from app.utilities.dependencies import db_dependency, user_dependency
from app.utilities.security import hash_password, create_access_token

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_user(db: db_dependency, create_user_request: CreateUserRequest):

    user_with_same_username = get_user_by_username(create_user_request.username, db)
    if user_with_same_username: raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                                    detail='User with this username already exists')

    user_with_same_email = get_user_by_email(create_user_request.email, db)
    if user_with_same_email : raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                                  detail='User with this email already exists')

    create_user_model = User(
        username= create_user_request.username,
        email= create_user_request.email,
        password_hash= hash_password(create_user_request.password),
        first_name= create_user_request.first_name,
        last_name = create_user_request.last_name,
    )

    db.add(create_user_model)
    db.commit()


@router.post("/login")
async def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dependency):

    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Incorrect username or password')

    token = create_access_token(user.username, user.id, timedelta(hours=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    return {'access_token': token, 'token_type': 'bearer'}


@router.get("/me", response_model=ReadMeResponse, status_code=status.HTTP_200_OK)
async def read_me(user: user_dependency, db: db_dependency):

    user = get_user_by_id(user['id'], db)
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    return user
