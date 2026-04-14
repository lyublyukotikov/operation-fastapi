from sqlalchemy.orm import Session
from app.model import User

# получение пользователя из бд
def get_user(db: Session, login:str) -> User:
    return db.query(User).filter(User.login == login).scalar()

# создание пользователя в бд
def create_user(db: Session, login: str) -> User:
    user = User(login=login)
    db.add(user)
    db.flush()
    return user
