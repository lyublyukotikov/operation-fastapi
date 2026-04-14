from decimal import Decimal
from sqlalchemy.orm import Session
from app.enum import OperationType
from app.model import User
from app.schemas import OperationRequest, OperationResponse
from app.repository import wallets as wallets_repository
from fastapi import HTTPException
from app.repository import operations as operations_repository
from datetime import datetime
from app.service.exchange import get_exchange_rate

# прибавление суммы
def add_income(db: Session, current_user: User,  operation: OperationRequest) -> OperationResponse:
        # если кошелька для такого пользователя нет выбрасываем ошибку
        if not wallets_repository.is_wallet_exist(db, current_user.id, operation.wallet_name):
            raise HTTPException(
                status_code=404,
                detail=f"Wallet '{operation.wallet_name} not found"
            )
        # если все окей добавляем баланс и создаем операцию
        wallet = wallets_repository.add_income(db, current_user.id, operation.wallet_name, operation.amount)
        # создаем операцию и связываем с кошельком по id
        operation = operations_repository.create_operation(
            db=db,
            wallet_id=wallet.id,
            type=OperationType.INCOME,
            amount=operation.amount,
            currency=wallet.currency,
            category=operation.description,
        )
        # делаем commit чтобы сохранить
        db.commit()
        # возвращаем модель операции
        return OperationResponse.model_validate(operation)

# уменьшение суммы
def add_expense(db: Session, current_user: User, operation: OperationRequest) -> OperationResponse:
        # если кошелька для такого пользователя нет выбрасываем ошибку
        if not wallets_repository.is_wallet_exist(db, current_user.id, operation.wallet_name):
            raise HTTPException(
                status_code=404,
                detail=f"Wallet '{operation.wallet_name} not found"
            )
        # получаем баланс кошелька
        wallet = wallets_repository.get_wallet_balance_by_name(db, current_user.id, operation.wallet_name)
        # если баланса на кошельке меньше чем мы будем отнимать
        if wallet.balance < operation.amount:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient funds. Available: {wallet.balance}"
            )
        # отнимаем баланс
        wallet = wallets_repository.add_expense(db, current_user.id, operation.wallet_name, operation.amount)
        # создаем операцию
        operation = operations_repository.create_operation(
            db=db,
            wallet_id=wallet.id,
            type=OperationType.EXPENSE,
            amount=operation.amount,
            currency=wallet.currency,
            category=operation.description,
        )
        # делаем commit для фиксации
        db.commit()
        # возвращаем модель операции
        return OperationResponse.model_validate(operation)

#получения списка операций
def get_operation_list(db: Session, current_user: User, wallet_id: int | None = None, date_from: datetime | None = None, date_to: datetime | None = None,) -> list[OperationResponse]:
    if wallet_id:
        # получаем кошелек пользователя
        wallet = wallets_repository.get_wallet_by_id(db, current_user.id, wallet_id)
        # если кошелька нет ошибка
        if not wallet:
            raise HTTPException(
                status_code=404,
                detail=f"Wallet '{wallet_id}' not found"
            )
        # кладем id полученного кошелька
        wallets_ids = [wallet.id]
    # если id кошелька не передан тогда собираем все кошельки этого пользователя
    else:
        wallets = wallets_repository.get_all_wallets(db, current_user.id)
        wallets_ids = [w.id for w in wallets]

    # получаем операции по этим кошелькам
    operations = operations_repository.get_operations_list(db, wallets_ids, date_from, date_to)
    # возвращаем результат
    result = []
    for operation in operations:
        result.append(OperationResponse.model_validate(operation))
    return result

# перевод из кошелька в кошелек
async def transfer_between_wallets(db: Session, user_id: int, from_wallet_id: int, to_wallet_id: int, amount: Decimal) -> OperationResponse:
    # получаем иходный кошелек
    from_wallet = wallets_repository.get_wallet_by_id(db, user_id, from_wallet_id)
    # целевой целевой кошелек
    to_wallet = wallets_repository.get_wallet_by_id(db, user_id, to_wallet_id)
    # любой из кошельков не найден
    if not from_wallet or not to_wallet:
        raise HTTPException(404, "Wallet not found")
    # проверяем достаточно ли передаваемых средств
    if from_wallet.balance < amount:
        raise HTTPException(400, f"Not enough money: {from_wallet.balance} {from_wallet.currency}")
    # сколько придет получателю
    # если в кошельке была другая валюта, значит необходимо сделать перевод валют
    target_amount = amount
    if from_wallet.currency != to_wallet.currency:
        exchange_rate = await get_exchange_rate(from_wallet.currency, to_wallet.currency)
        # конвертируем сумму
        target_amount = round(amount * exchange_rate, 2)
    # списываем
    from_wallet.balance = round(from_wallet.balance - amount, 2)
    # зачисляем
    to_wallet.balance = round(to_wallet.balance + target_amount, 2)
    operation = operations_repository.create_operation(
        db=db,
        wallet_id=from_wallet.id,
        type=OperationType.TRANSFER,
        amount=target_amount,
        currency=to_wallet.currency,
        category="перевод",
    )
    # делаем изменения
    db.add(from_wallet)
    db.add(to_wallet)
    db.add(operation)
    # делаем commit для фиксации
    db.commit()
    return OperationResponse.model_validate(operation)
