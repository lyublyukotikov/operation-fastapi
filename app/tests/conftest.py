from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from typing import Generator
from sqlalchemy.orm import Session
from app.database import Base
from app.dependency import get_db
from main import app
from fastapi.testclient import TestClient
import pytest

# тестовая бд
TEST_DATABASE_URL = "sqlite:///./test.db"

test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})

# создание тестовой сесии
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

def get_test_db() -> Generator[Session, None, None]:
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = get_test_db

# фикстура для работы с клиентом
@pytest.fixture()
def client():
    yield TestClient(app)

# фикстура срабатывает перед тестом она запускается перед каждым тестом потому что autouse, даже если зависимость не передали явно
@pytest.fixture(autouse=True)
def setup_db():
    # Пересоздаем все таблицы перед тестом
    Base.metadata.create_all(bind=test_engine)
    yield
    # после выполнения тестов очищаем базу дынных
    Base.metadata.drop_all(bind=test_engine)

# срабатывает перед тестом создаем сессию после теста закрывает
@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    # Создаем тестовую сессию для теста
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()
