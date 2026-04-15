from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4

from src.domain.value_objects import ReservationStatus, SpotType
from src.domain.entities.vehicle import Vehicle
from src.domain.entities.parking_spot import ParkingSpot


@dataclass
class Reservation:
    vehicle: Vehicle
    spot_type: SpotType           # requested spot type — actual spot assigned on arrival
    start_time: datetime          # when the reserved window begins
    end_time: datetime            # when the reserved window ends
    id: str = field(default_factory=lambda: str(uuid4()))
    status: ReservationStatus = ReservationStatus.CONFIRMED
    assigned_spot: ParkingSpot | None = None  # set when vehicle actually arrives
    created_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self):
        if self.end_time <= self.start_time:
            raise ValueError("Reservation end_time must be after start_time")

    def is_active(self) -> bool:
        now = datetime.utcnow()
        return (
            self.status == ReservationStatus.CONFIRMED
            and self.start_time <= now <= self.end_time
        )

    def is_expired(self) -> bool:
        return datetime.utcnow() > self.end_time and self.status == ReservationStatus.CONFIRMED

    def check_in(self, spot: ParkingSpot) -> None:
        """Vehicle has arrived — assign the actual spot."""
        if not self.is_active():
            raise ValueError(
                f"Reservation {self.id[:8]} is not active (status: {self.status.value})"
            )
        self.assigned_spot = spot
        self.status = ReservationStatus.COMPLETED

    def cancel(self) -> None:
        if self.status in (ReservationStatus.COMPLETED, ReservationStatus.CANCELLED):
            raise ValueError(f"Cannot cancel reservation with status: {self.status.value}")
        self.status = ReservationStatus.CANCELLED

    def expire(self) -> None:
        """Called by a background job when vehicle never shows up."""
        if self.status == ReservationStatus.CONFIRMED:
            self.status = ReservationStatus.EXPIRED

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Reservation):
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    def __repr__(self) -> str:
        return f"Reservation(id={self.id[:8]}, plate={self.vehicle.license_plate}, status={self.status.value})"
