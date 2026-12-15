from datetime import datetime, timezone
from sqlalchemy import Integer, String, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column
from database import Base

class Scan(Base):
  __tablename__ = "scans"

  id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
  ruleset_version: Mapped[str] = mapped_column(String)
  input_config: Mapped[dict] = mapped_column(JSON)
  score: Mapped[int | None] = mapped_column(Integer, nullable=True)
  rules_evaluated: Mapped[int] = mapped_column(Integer)
  rules_total: Mapped[int] = mapped_column(Integer)
  unknowns: Mapped[list] = mapped_column(JSON)
  findings: Mapped[list] = mapped_column(JSON)
  created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))