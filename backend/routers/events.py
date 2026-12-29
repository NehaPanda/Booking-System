from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.core.dependencies import get_current_user, get_db
from backend.models.booking import Booking
from backend.models.event import Event
from backend.models.user import User
from backend.schemas.event import EventCreate, EventResponse

router = APIRouter(prefix="/api/v1/events", tags=["Events"])


def require_event_manager(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role not in {"organizer", "admin"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only organizers or admins can manage events.",
        )
    return current_user


@router.get("/", response_model=list[EventResponse])
def list_events(db: Session = Depends(get_db)):
    return db.query(Event).all()


@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found.")
    return event


@router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    payload: EventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_event_manager),
):
    data = payload.model_dump()
    event = Event(**data, available_seats=payload.total_seats, organizer_id=current_user.id)
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_event_manager),
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found.")

    if current_user.role != "admin" and event.organizer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own events.",
        )
    db.delete(event)
    db.commit()


@router.post("/{event_id}/book", status_code=status.HTTP_200_OK)
def book_event_seat(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found.")

    updated_rows = (
        db.query(Event)
        .filter(Event.id == event_id, Event.available_seats > 0)
        .update(
            {Event.available_seats: Event.available_seats - 1},
            synchronize_session=False,
        )
    )

    if updated_rows == 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No available seats left for this event.",
        )

    booking = Booking(
        event_id=event_id,
        user_id=current_user.id,
        status="confirmed",
    )
    db.add(booking)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already booked this event.",
        )

    db.refresh(booking)
    db.refresh(event)

    return {
        "booking_id": booking.id,
        "event_id": event.id,
        "booked_by": current_user.id,
        "status": booking.status,
        "remaining_seats": event.available_seats,
    }