from decimal import Decimal
from pydantic import BaseModel, Field, field_validator, model_validator
from app.enum import CurrentEnum
from datetime import datetime

# схема валидации для операции
class OperationRequest(BaseModel):
    wallet_name: str = Field(..., max_length=127)
    amount: Decimal
    description: str | None = Field(None, max_length=255)

    @field_validator('amount')
    def amount_must_be_positive(cls, v:Decimal ) -> Decimal:
        # проверяем что значение > 0б
        if v <=0:
            raise ValueError("Amount must be positive")
        # возвращаем значение если все ок
        return v
    @field_validator("wallet_name")
    def wallet_name_not_empty(cls, v:str) -> str:
        # убираем пробелы по краям
        v = v.strip()
        # проверяем что строка не пустая
        if not v:
            raise ValueError("Wallet name cannot be empty")
        # возвратить очищенное значение
        return v

# схема валидации для создания кошелька
class CreateWalletRequest(BaseModel):
    name: str = Field(..., max_length=127)
    initial_balance: Decimal = 0
    currency: CurrentEnum = CurrentEnum.RUB

    @field_validator("name")
    def name_not_empty(cls, v:str) -> str:
        # убираем пробелы по краям
        v = v.strip()
        # проверяем что строка не пустая
        if not v:
            raise ValueError("Wallet name cannot be empty")
        # возвратить очищенное значение
        return v

    @field_validator('initial_balance')
    def balance_not_negative(cls, v:Decimal ) -> Decimal:
        # проверяем что значение > 0б
        if v < 0:
            raise ValueError("Amount can not be negative")
        # возвращаем значение если все ок
        return v

# схема валидации для перевода валюты из кошелька в кошелек
class TransferCreateSchema(BaseModel):
    from_wallet_id: int
    to_wallet_id: int
    amount: Decimal

    @model_validator(mode="after")
    def check_wallets(self):
        if self.from_wallet_id == self.to_wallet_id:
            raise ValueError("Same wallet ids!")
        return self

    @field_validator("amount")
    @classmethod
    def amount_gt_zero(cls, v: Decimal) -> Decimal:
        # не может быть отрицательный перевод
        if v < 0:
            raise ValueError("Amount cannot be negative")
        return v

class UserRequest(BaseModel):
    login: str = Field(..., max_length=127)

class UserResponse(UserRequest):
    model_config = {"from_attributes": True}
    id: int

class WalletResponse(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    name: str
    balance: Decimal
    currency: CurrentEnum

class OperationResponse(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    wallet_id: int
    type: str
    amount: Decimal
    currency: CurrentEnum
    category: str | None
    subcategory: str | None
    created_at: datetime

class TotalBalance(BaseModel):
    total_balance: Decimal
