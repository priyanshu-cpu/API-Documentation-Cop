import jwt
from pwdlib import PasswordHash
from fastapi.security import OAuth2PasswordBearer
from datetime import datetime, UTC, timedelta
from app.config import settings
from fastapi import Depends, HTTPException


password_hash = PasswordHash.recommended()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/users/token')


def generate_password_hash(password: str):
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str):
    return password_hash.verify(plain_password, hashed_password)


def create_token(data: dict):
    to_encode = data.copy()

    expire = datetime.now(UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})

    return jwt.encode(to_encode, settings.SECRET_KEY, settings.ALGORITHM)



def get_current_user(token: str = ):
