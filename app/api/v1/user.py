from fastapi.params import Depends
from sqlalchemy.orm import Session
from app.dependency import get_db, get_current_user
from fastapi import APIRouter
from app.model import User
from app.schemas import UserRequest, UserResponse
from app.service import users as user_service

router = APIRouter()

# создание пользователя
@router.post("/users", response_model=UserResponse)
def create_user(payload: UserRequest, db: Session = Depends(get_db)):
    return user_service.create_user(db, payload.login)

# получение пользователя
@router.get("/users/me", response_model=UserResponse)
def get_current_user(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate(current_user)
