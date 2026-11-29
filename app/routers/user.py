from fastapi import APIRouter, Depends, HTTPException, Request, status
from app.schemas import UserResponse, UserCreate
from app.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import User
from app.auth import generate_password_hash, verify_password, get_current_user


router = APIRouter(prefix='/users', tags=['Users'])


@router.post("/register", status_code=201, response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    is_user = db.scalar(select(User).where(User.username == user.username))

    if not is_user:
        raise HTTPException(status_code=409, detail="username already exists")

    hashed_password = generate_password_hash(user.password)

    new_user = User(
        username= user.username,
        hashed_password= hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh()

    return new_user

