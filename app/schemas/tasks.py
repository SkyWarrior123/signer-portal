from pydantic import BaseModel, EmailStr
from typing import List, Optional

class SignatureField(BaseModel):
    page: int
    x: int
    y: int
    width: int
    height: int

class SignerInfo(BaseModel):
    name: Optional[str] = None
    email: EmailStr
    order: int  # 1 or 2

class TaskCreate(BaseModel):
    mediation_mode: str           # "mediated_by_gmail" | "creator_is_signer_A"
    signature_mode: str           # "typed" | "image" | "pades"
    signers: List[SignerInfo]     # exactly 2 entries expected
    fields: List[SignatureField]  # exactly 2 entries expected

class TaskSummary(BaseModel):
    id: int
    status: str
    mediation_mode: str
    signature_mode: str
    created_at: str

    class Config:
        from_attributes = True
