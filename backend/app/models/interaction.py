from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Interaction(Base):
    __tablename__ = "interactions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    hcp_id: Mapped[int] = mapped_column(ForeignKey("hcps.id"), index=True)
    channel: Mapped[str] = mapped_column(String(40), default="In-person")
    interaction_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    products_discussed: Mapped[list] = mapped_column(JSON, default=list)
    discussion_topics: Mapped[list] = mapped_column(JSON, default=list)
    samples_dropped: Mapped[list] = mapped_column(JSON, default=list)
    outcome: Mapped[str] = mapped_column(String(120), default="Logged")
    sentiment: Mapped[str] = mapped_column(String(40), default="Neutral")
    next_step: Mapped[str] = mapped_column(String(250), default="")
    follow_up_date: Mapped[str] = mapped_column(String(40), default="")
    raw_notes: Mapped[str] = mapped_column(Text, default="")
    ai_summary: Mapped[str] = mapped_column(Text, default="")
    compliance_flags: Mapped[list] = mapped_column(JSON, default=list)
    extracted_entities: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")
