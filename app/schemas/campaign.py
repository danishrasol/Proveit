from typing import Optional
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class CampaignCreate(BaseModel):
    target_title: Optional[str] = None
    target_company_size: Optional[str] = None
    target_industry: Optional[str] = None
    pain_statement: Optional[str] = None
    total_goal: Optional[int] = None


class CampaignOut(BaseModel):
    id: UUID
    user_id: UUID
    target_title: Optional[str]
    target_company_size: Optional[str]
    target_industry: Optional[str]
    pain_statement: Optional[str]
    total_goal: Optional[int]
    status: str
    created_at: datetime
    ends_at: datetime

    model_config = {"from_attributes": True}


class CampaignWithStats(CampaignOut):
    emails_sent: int
    opened: int
    replies: int
    reply_rate: float
    days_remaining: int


class CampaignCreated(BaseModel):
    campaign_id: UUID
    ends_at: datetime
