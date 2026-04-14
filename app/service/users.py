from sqlalchemy.orm import Session
from app.repository import users as users_repository
from app.schemas import UserResponse
from fastapi import HTTPException

# создание пользователя
def create_user(db:Session, login: str) -> UserResponse:
    # проверка на уникальность пользоватля
    if users_repository.get_user(db, login):
        raise HTTPException(
            status_code=400,
            detail="User already exists"
        )
    # создание пользователя в бд
    user = users_repository.create_user(db, login)
    # commit изменений
    db.commit()
    return UserResponse.model_validate(user)
