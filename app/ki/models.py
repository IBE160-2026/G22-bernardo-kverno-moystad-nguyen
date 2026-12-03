"""Kvotetabell for KI-forespørsler (AD-12)."""

from datetime import datetime

from sqlalchemy import ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, UtcDateTime


class KiBruk(Base):
    __tablename__ = "ki_bruk"
    __table_args__ = (Index("ix_ki_bruk_bruker_tid", "bruker_id", "tidspunkt"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    bruker_id: Mapped[int] = mapped_column(ForeignKey("bruker.id"))
    tidspunkt: Mapped[datetime] = mapped_column(UtcDateTime(), index=True)
