from sqlmodel import SQLModel, Field
from typing import Optional

class LedgerEntry(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    customer_name: str
    amount: float
    description: str
    is_paid: bool = Field(default=False)

class LedgerEntryCreate(SQLModel):
    customer_name: str
    amount: float
    description: str

class LedgerEntryUpdate(SQLModel):
    customer_name: Optional[str]
    amount: Optional[int]
    description: Optional[str]

class PromptRequest(SQLModel):
    text: str

class QuestionRequest(SQLModel):
    question: str