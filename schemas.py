from pydantic import BaseModel, Field, StringConstraints
from typing import Optional, Annotated
from enum import Enum

# Enum for dropdown
class TransactionType(str, Enum):
    income = "income"
    expense = "expense"

class Transaction(BaseModel):
    amount: float = Field(
        ...,
        description="Amount of the transaction (positive number)",
        example=1500.75
    )
    type: TransactionType = Field(
        ...,
        description="Transaction type. Choose from dropdown: income or expense",
        example="income"
    )
    category: str = Field(
        ...,
        description="Category of the transaction (e.g., Food, Rent, Salary)",
        example="Food"
    )
    date: Annotated[
        str,
        StringConstraints(pattern=r"^\d{4}-\d{2}-\d{2}$")
    ] = Field(
        ...,
        description="Date of transaction in YYYY-MM-DD format",
        example="2025-10-01"
    )
    note: Optional[str] = Field(
        None,
        description="Optional note about the transaction",
        example="Dinner at restaurant"
    )

class TransactionOut(Transaction):
    id: int

class Summary(BaseModel):
    total_income: float
    total_expenses: float
    balance: float
