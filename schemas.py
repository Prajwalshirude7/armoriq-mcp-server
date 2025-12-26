from pydantic import BaseModel, validator
from datetime import datetime

class AccountCreate(BaseModel):
    name: str

    @validator("name")
    def name_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("name must not be empty")
        return v.strip()

class TransactionRequest(BaseModel):
    account_id: int
    amount: float

    @validator("amount")
    def amount_positive(cls, v):
        if v <= 0:
            raise ValueError("amount must be positive")
        return v

class TransactionOut(BaseModel):
    id: int
    account_id: int
    type: str
    amount: float
    timestamp: datetime

    class Config:
        orm_mode = True
