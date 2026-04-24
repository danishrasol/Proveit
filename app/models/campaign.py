import uuid

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    target_title = Column(String, nullable=True)
    target_company_size = Column(String, nullable=True)
    target_industry = Column(String, nullable=True)
    pain_statement = Column(Text, nullable=True)
    total_goal = Column(Integer, nullable=True)
    status = Column(String, nullable=False, default="active")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    ends_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("(now() + interval '14 days')"),
    )

    user = relationship("User", back_populates="campaigns")
    prospects = relationship("Prospect", back_populates="campaign", cascade="all, delete-orphan")
