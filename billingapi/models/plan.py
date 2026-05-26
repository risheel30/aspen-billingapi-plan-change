from decimal import Decimal

from pydantic import BaseModel


class Plan(BaseModel):
    id: str
    name: str
    price: Decimal
    period: str
    features: list[str]
