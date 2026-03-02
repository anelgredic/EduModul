from datetime import timedelta

from fastapi import HTTPException
from jose import jwt
import pytest
from app.auth.services.auth import authenticate_user
from app.utilities.dependencies import get_db, get_current_user
from app.utilities.security import create_access_token
from .utils import *

app.dependency_overrides[get_db] = override_get_db()

def test_authenticate_user(test_user):

    db = TestingSessionLocal()

    authenticated_user = authenticate_user(test_user.username, "String1!", db)
    assert authenticated_user is not None


def test_create_access_token():

    username = "test_user"
    user_id = "952b1124-9d32-4beb-9cbd-4aa787ad9686"
    expires_delta = timedelta(minutes=60)

    token = create_access_token(username, user_id, expires_delta)

    decoded_token = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])

    assert decoded_token['sub'] == username
    assert decoded_token['id'] == user_id


@pytest.mark.asyncio
async def test_get_current_user_valid_token():

    encode = {'sub': 'test_username', 'id': 'b6eda7cb-81f5-45bd-bc56-0c76a44e3410'}
    token = jwt.encode(encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    user = await get_current_user(token=token)
    assert user == {'username': 'test_username', 'id': 'b6eda7cb-81f5-45bd-bc56-0c76a44e3410'}


@pytest.mark.asyncio
async def test_get_current_user_missing_payload():

    encode = {'sub': 'test_username'}
    token = jwt.encode(encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


    with pytest.raises(HTTPException) as excinfo:
        await get_current_user(token=token)

    assert excinfo.value.status_code == 401
    assert excinfo.value.detail == 'Could not validate user.'
