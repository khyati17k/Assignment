from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class HCP(Base):
    __tablename__ = "hcps"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), index=True)
    specialty: Mapped[str] = mapped_column(String(120))
    institution: Mapped[str] = mapped_column(String(180))
    territory: Mapped[str] = mapped_column(String(80))
    segment: Mapped[str] = mapped_column(String(50), default="Core")

    interactions = relationship("Interaction", back_populates="hcp")
