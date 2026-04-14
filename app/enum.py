from enum import StrEnum, auto

class CurrentEnum(StrEnum):
    RUB = auto()
    USD = auto()
    EUR = auto()

class OperationType(StrEnum):
    EXPENSE = auto()
    INCOME = auto()
    TRANSFER = auto()
