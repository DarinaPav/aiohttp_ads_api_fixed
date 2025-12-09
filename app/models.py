from pydantic import BaseModel
from typing import Optional

class AdCreate(BaseModel):
    title: str
    description: Optional[str] = None
    owner: str

class AdUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    owner: Optional[str] = None