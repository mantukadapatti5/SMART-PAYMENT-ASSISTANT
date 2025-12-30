from pydantic import BaseModel
from typing import List, Optional


class Transaction(BaseModel):
    id: Optional[str]
    user_id: str
    date: str
    description: str
    amount: float
    category: Optional[str] = None


class DetectRequest(BaseModel):
    transactions: List[Transaction]


class OneClickRequest(BaseModel):
    transaction_id: str


class SpendRequest(BaseModel):
    user_id: str
    months: Optional[int] = 3
