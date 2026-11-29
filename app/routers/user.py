from fastapi import APIRouter, Depends, HTTPException, Request, status
from app.schemas import UserResponse, UserCreate, Token
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import User
from app.auth import generate_password_hash, verify_password, create_token, get_current_user
from fastapi.security import OAuth2PasswordRequestForm


router = APIRouter(prefix='/users', tags=['Users'])


@router.post("/register", status_code=201, response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    is_user = db.scalar(select(User).where(User.username == user.username))

    if is_user:
        raise HTTPException(status_code=409, detail="username already exists")

    hashed_password = generate_password_hash(user.password)

    new_user = User(
        username= user.username,
        hashed_password= hashed_password
    )

    db.add(new_user)
    try:
        db.commit()

    except IntegrityError:
        db.rollback()

        existing_user = db.scalar(select(User).where(User.username == user.username))
        if existing_user is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Username already exists') from None

        raise

    db.refresh(new_user)
    return new_user


@router.post("/token", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm= Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == form_data.username))

    if not user or not verify_password(form_data.password,user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_token({
        "sub": str(user.id)
    })

    return Token(
        access_token=token,
        token_type="bearer"
    )


@router.get("/me", response_model=UserResponse)
def get_me(user: User = Depends(get_current_user)):
    return user
    