from app.enum import CurrentEnum
from app.model import Wallet, User
from sqlalchemy.orm import Session
from decimal import Decimal

# проверка наличия кошелька
def is_wallet_exist(db: Session, user_id: int, wallet_name: str) -> bool:
        return db.query(Wallet).filter(Wallet.name == wallet_name, Wallet.user_id == user_id).first() is not None

# добавляем баланс
def add_income(db: Session, user_id: int, wallet_name: str, amount: Decimal) -> Wallet:
        wallet = db.query(Wallet).filter(Wallet.name == wallet_name, Wallet.user_id == user_id).first()
        wallet.balance += amount
        return wallet

# получения баланса кошелька
def get_wallet_balance_by_name(db: Session, user_id: int, wallet_name: str) -> Wallet:
        wallet = db.query(Wallet).filter(Wallet.name == wallet_name, Wallet.user_id == user_id).first()
        return wallet

# уменьшаем баланс
def add_expense(db: Session, user_id: int, wallet_name: str, amount: Decimal) -> Wallet:
        wallet = db.query(Wallet).filter(Wallet.name == wallet_name, Wallet.user_id == user_id).first()
        wallet.balance -= amount
        return wallet

# получение всех кошельков
def get_all_wallets(db: Session, user_id: int) -> list[Wallet]:
        return db.query(Wallet).filter(Wallet.user_id == user_id).all()

# создание нового кошелька для пользователя
def create_wallet(db: Session, user_id: int, wallet_name: str, amount: Decimal, currency: CurrentEnum) -> Wallet:
        wallet = Wallet(name=wallet_name, balance=amount, user_id=user_id, currency=currency)
        db.add(wallet)
        db.flush()
        return wallet

# проверка существования кошелька с указанным названием у пользователя
def get_wallet_by_id(db: Session, user_id: int, wallet_id: int) -> Wallet | None:
        return db.query(Wallet).filter(Wallet.id == wallet_id, Wallet.user_id == user_id).scalar()
