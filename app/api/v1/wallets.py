from fastapi.params import Depends
from sqlalchemy.orm import Session
from app.dependency import get_db, get_current_user
from app.model import User
from app.service import wallets as wallets_service
from fastapi import APIRouter
from app.schemas import CreateWalletRequest, WalletResponse

router = APIRouter()

# получение баланса всех кошельков у пользователя (дополнительно зависимость на определение валидности пользователя)
@router.get("/balance")
async def get_balance(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await wallets_service.get_balance(db, current_user)

# создание кошелька пользователем (дополнительно зависимость на определение валидности пользователя)
@router.post("/wallets", response_model=WalletResponse)
def create_wallet(wallet: CreateWalletRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return wallets_service.create_wallet(db, current_user,  wallet)

# получение всех кошельков
@router.get("/wallets", response_model=list[WalletResponse])
def get_all_wallets(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return wallets_service.get_all_wallets(db, current_user)
