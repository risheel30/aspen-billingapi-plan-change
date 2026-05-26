from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class InvoiceLine(BaseModel):
    description: str
    amount: Decimal


class Invoice(BaseModel):
    id: str = ""
    user_id: str
    subscription_id: str
    amount: Decimal
    status: str
    issued_at: datetime
    lines: list[InvoiceLine] = Field(default_factory=list)
