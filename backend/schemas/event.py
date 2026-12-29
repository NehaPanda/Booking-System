from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from pydantic import BaseModel, Field , field_validator


# Input Schema
class EventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    venue: str
    total_seats: int = Field(gt=0)


# Output Schema
class EventResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    venue: str
    total_seats: int
    available_seats: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EventUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1)
    venue: Optional[str] = Field(default=None, min_length=1)
    total_seats: Optional[int] = Field(default=None, gt=0)
    description: Optional[str] = None
#Whenever someone sends a value for title, venue, or total_seats, run my custom validation function
#This tells Python that the method belongs to the class rather than an individual object.
# - cls → EventUpdate class.
# - value → Actual value received for the field.
    @field_validator("title", "venue", "total_seats")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("This field cannot be null")
        return value