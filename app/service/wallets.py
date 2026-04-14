from decimal import Decimal
from app.service import exchange as exchange_service
from app.enum import CurrentEnum
from app.model import User
from app.schemas import CreateWalletRequest, WalletResponse, TotalBalance
from fastapi import HTTPException
from app.repository import wallets as wallets_repository
from sqlalchemy.orm import Session

# получение баланса кошелька у пользователя
async def get_balance(db: Session, current_user: User) -> TotalBalance:
        # получение всех кошельков пользователя
        wallets = wallets_repository.get_all_wallets(db, current_user.id)
        total_balance = Decimal(0)
        for wallet in wallets:
            if wallet.currency == CurrentEnum.RUB:
                total_balance += wallet.balance
            else:
                exchange_rate = await exchange_service.get_exchange_rate(wallet.currency, CurrentEnum.RUB)
                total_balance += exchange_rate * wallet.balance
        return TotalBalance(total_balance=total_balance)

# создание кошелька пользователем
def create_wallet(db: Session, current_user: User, wallet: CreateWalletRequest) -> WalletResponse:
        # проверка на существование такого же кошелька у этого пользователя
        if wallets_repository.is_wallet_exist(db, current_user.id, wallet.name):
            raise HTTPException(status_code=404, detail= f"Wallet '{wallet.name}' already exists")
        # создание кошелька
        wallet = wallets_repository.create_wallet(db, current_user.id, wallet.name, wallet.initial_balance, wallet.currency)
        # commit для фиксации
        db.commit()
        return WalletResponse.model_validate(wallet)

# получение всех кошельков
def get_all_wallets(db: Session, current_user: User) -> list[WalletResponse]:
    wallets = wallets_repository.get_all_wallets(db, current_user.id)
    return [WalletResponse.model_validate(wallet) for wallet in wallets]
