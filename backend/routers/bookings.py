from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.dependencies import get_current_user, get_db
from backend.models.booking import Booking
from backend.models.event import Event
from backend.models.user import User

router = APIRouter(prefix="/api/v1/bookings", tags=["Bookings"])


@router.get("/me")
def list_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bookings = (
        db.query(Booking)
        .filter(Booking.user_id == current_user.id)
        .order_by(Booking.id.desc())
        .all()
    )
    return [
        {
            "booking_id": b.id,
            "event_id": b.event_id,
            "status": b.status,
            "created_at": b.created_at,
        }
        for b in bookings
    ]


@router.post("/{booking_id}/cancel", status_code=status.HTTP_200_OK)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found.",
        )

    if booking.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only cancel your own bookings.",
        )

    if booking.status == "cancelled":
        event = db.query(Event).filter(Event.id == booking.event_id).first()
        return {
            "booking_id": booking.id,
            "event_id": booking.event_id,
            "status": booking.status,
            "remaining_seats": event.available_seats if event else None,
        }

    event = db.query(Event).filter(Event.id == booking.event_id).first()
    booking.status = "cancelled"

    if event:
        event.available_seats = min(event.total_seats, event.available_seats + 1)

    db.commit()
    db.refresh(booking)

    return {
        "booking_id": booking.id,
        "event_id": booking.event_id,
        "status": booking.status,
        "remaining_seats": event.available_seats if event else None,
    }
