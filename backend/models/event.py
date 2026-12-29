from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime ,ForeignKey
from backend.db.database import Base

class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)

    # 1. Description - Optional field
    description = Column(String, nullable=True)

    # 2. Venue - Mandatory field
    venue = Column(String, nullable=False)

    # 3. Total seats - Mandatory field
    total_seats = Column(Integer, nullable=False)

    # 4. Available seats - Mandatory field
    available_seats = Column(Integer, nullable=False)
    organizer_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # 5. Created timestamp , when you will create any event like playconecrt , ipl , it will add created date and timestamp
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )