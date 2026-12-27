from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field
Priority = Literal["low", "medium", "high"]
Status = Literal["pending", "approved", "rejected", "done"]
class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=3, max_length=12000)
class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=240)
    description: str | None = None
    category: str | None = Field(default=None, max_length=80)
    priority: Priority | None = None
    due_date: str | None = Field(default=None, max_length=40)
    status: Status | None = None
class TaskOut(BaseModel):
    id: int
    title: str
    description: str
    category: str
    priority: str
    due_date: str | None
    status: str
    source: str
    created_at: datetime
    model_config = {"from_attributes": True}
class AnalysisOut(BaseModel):
    id: int
    summary: str
    category: str
    priority: str
    provider: str
    tasks: list[TaskOut]
