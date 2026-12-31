
from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal


class Expense(BaseModel):

    amount: Optional[float] = Field(
        default=None,
        description="Expense amount. Null if unclear."
    )

    currency: Literal["EGP"] = "EGP"

    category: Literal[
        "fuel",
        "parking",
        "spare_parts",
        "meals",
        "other"
    ]

    description: str

    date: Optional[str] = None

    needs_clarification: bool = False

    clarification_question: Optional[str] = None

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value):
        if value is not None and value <= 0:
            raise ValueError("Expense amount must be greater than zero")
        return value


class ExpenseExtraction(BaseModel):

    expenses: list[Expense]
