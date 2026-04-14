from decimal import Decimal
from app.model import User, Wallet

# тест на ручку
def test_add_expense_success(db_session, client):
    # Arrange подготавливаем данные
    user = User(login="test")
    db_session.add(user)
    db_session.flush()
    wallet = Wallet(name="card", balance=200, user_id= user.id)
    db_session.add(wallet)
    db_session.commit()
    db_session.refresh(wallet)

    # Act делаем запрос
    response = client.post(
        "/api/v1/operations/expense",
        json={
            "wallet_name": "card",
            "amount": 50.0,
            "description": "Food"
        },
        headers={"Authorization": f"Bearer {user.login}"}
    )

    # Assert сравниваем результаты
    assert response.status_code == 200
    assert response.json()["message"] == "Expense added"
    assert Decimal(str(response.json()["amount"])) == Decimal(50)
    assert response.json()["description"] == "Food"
    assert  Decimal(str(response.json()["new_balance"])) == Decimal(150)

# тест на валидацию ручки
def test_add_expense_negative_amount(db_session, client):
    # Arrange подготавливаем данные
    user = User(login="test")
    db_session.add(user)
    db_session.flush()
    wallet = Wallet(name="card", balance=200, user_id= user.id)
    db_session.add(wallet)
    db_session.commit()
    db_session.refresh(wallet)

    # Act делаем запрос
    response = client.post(
        "/api/v1/operations/expense",
        json={
            "wallet_name": "card",
            "amount": -100.0,
            "description": "Food"
        },
        headers={"Authorization": f"Bearer {user.login}"}
    )

    assert response.status_code == 422

# тест на то что название кошелека не пустое
def test_add_expense_empty_name(db_session, client):
    # Arrange подготавливаем данные
    user = User(login="test")
    db_session.add(user)
    db_session.flush()
    wallet = Wallet(name="card", balance=200, user_id= user.id)
    db_session.add(wallet)
    db_session.commit()
    db_session.refresh(wallet)

    # Act делаем запрос
    response = client.post(
        "/api/v1/operations/expense",
        json={
            "wallet_name": " ",
            "amount": -100.0,
            "description": "Food"
        },
        headers={"Authorization": f"Bearer {user.login}"}
    )

    assert response.status_code == 422

# тест на несуществующий кошелек
def test_add_expense_wallet_not_exist(db_session, client):
    # Arrange подготавливаем данные
    user = User(login="test")
    db_session.add(user)
    db_session.flush()
    db_session.commit()

    # Act делаем запрос
    response = client.post(
        "/api/v1/operations/expense",
        json={
            "wallet_name": "card",
            "amount": -100.0,
            "description": "Food"
        },
        headers={"Authorization": f"Bearer {user.login}"}
    )

    assert response.status_code == 422

# тест на аутендификацию
def test_add_expense_unauthorized(client):
    # Arrange подготавливаем данные

    # Act делаем запрос
    response = client.post(
        "/api/v1/operations/expense",
        json={
            "wallet_name": "card",
            "amount": -100.0,
            "description": "Food"
        },
        headers={"Authorization": f"Bearer notexists"}
    )

    assert response.status_code == 401

# тест на списание средств которых недостаточно на кошельке
def test_add_expense_not_enough_money(db_session, client):
    # Arrange подготавливаем данные
    user = User(login="test")
    db_session.add(user)
    db_session.flush()
    wallet = Wallet(name="card", balance=200, user_id= user.id)
    db_session.add(wallet)
    db_session.commit()
    db_session.refresh(wallet)

    # Act делаем запрос
    response = client.post(
        "/api/v1/operations/expense",
        json={
            "wallet_name": "card",
            "amount": 250.0,
            "description": "Food"
        },
        headers={"Authorization": f"Bearer {user.login}"}
    )

    # Assert сравниваем результаты
    assert response.status_code == 400
