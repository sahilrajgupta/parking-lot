from enum import Enum


class ReservationStatus(Enum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"   # vehicle arrived and used the reservation
    EXPIRED = "expired"       # vehicle never showed up
