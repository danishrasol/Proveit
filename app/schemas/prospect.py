from typing import Optional
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr


class ProspectCreate(BaseModel):
    contact_name: Optional[str] = None
    company_name: Optional[str] = None
    email: EmailStr
    personal_detail: Optional[str] = None


class ProspectUpdate(BaseModel):
    user_edited_body: Optional[str] = None
    status: Optional[str] = None


class ProspectOut(BaseModel):
    id: UUID
    campaign_id: UUID
    contact_name: Optional[str]
    company_name: Optional[str]
    email: EmailStr
    personal_detail: Optional[str]
    generated_subject: Optional[str]
    generated_body: Optional[str]
    user_edited_body: Optional[str]
    sent_at: Optional[datetime]
    opened_at: Optional[datetime]
    replied_at: Optional[datetime]
    reply_text: Optional[str]
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class GeneratedEmailOut(BaseModel):
    subject: str
    body: str
