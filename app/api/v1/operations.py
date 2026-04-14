from datetime import datetime
from app.service import operations as operations_service
from fastapi import APIRouter
from app.schemas import OperationRequest, OperationResponse, TransferCreateSchema
from fastapi.params import Depends, Query
from sqlalchemy.orm import Session
from app.dependency import get_db, get_current_user
from app.model import User

router = APIRouter()

# добавление суммы к балансу кошелька (дополнительно зависимость на определение валидности пользователя)
@router.post("/operations/income", response_model=OperationResponse)
def add_income(operation: OperationRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return operations_service.add_income(db, current_user, operation)

# уменьшение баланса на кошельке (дополнительно зависимость на определение валидности пользователя)
@router.post("/operations/expense", response_model=OperationResponse)
def add_expense(operation: OperationRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return operations_service.add_expense(db, current_user, operation)

# получение операций с фильтрами
@router.get("/operations", response_model=list[OperationResponse])
def get_operations_list(
        wallet_id: int | None = Query(None),
        date_from: datetime = Query(None),
        date_to: datetime = Query(None),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    return operations_service.get_operation_list(db, current_user, wallet_id, date_from, date_to)

# перевод с кошелька на кошелек
@router.post("/operations/transfer", response_model=OperationResponse)
async def create_transfer(payload: TransferCreateSchema, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return await operations_service.transfer_between_wallets(db, current_user.id, payload.from_wallet_id, payload.to_wallet_id, payload.amount)
