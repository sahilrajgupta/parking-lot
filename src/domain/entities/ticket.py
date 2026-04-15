from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4

from src.domain.value_objects import TicketStatus, Money
from src.domain.entities.vehicle import Vehicle
from src.domain.entities.parking_spot import ParkingSpot


@dataclass
class Ticket:
    vehicle: Vehicle
    parking_spot: ParkingSpot
    entry_time: datetime = field(default_factory=datetime.utcnow)
    id: str = field(default_factory=lambda: str(uuid4()))
    status: TicketStatus = TicketStatus.ACTIVE
    exit_time: datetime | None = None
    amount_due: Money | None = None  # calculated at exit by PricingService

    def duration_minutes(self) -> float:
        """How long the vehicle has been / was parked."""
        end = self.exit_time or datetime.utcnow()
        delta = end - self.entry_time
        return delta.total_seconds() / 60

    def close(self, amount_due: Money) -> None:
        """Called when vehicle is ready to exit — locks in the amount."""
        if self.status != TicketStatus.ACTIVE:
            raise ValueError(f"Cannot close ticket with status: {self.status.value}")
        self.exit_time = datetime.utcnow()
        self.amount_due = amount_due

    def mark_paid(self) -> None:
        """Called after payment is confirmed — allows barrier to open."""
        if self.amount_due is None:
            raise ValueError("Ticket must be closed before marking as paid")
        self.status = TicketStatus.PAID

    def cancel(self) -> None:
        if self.status == TicketStatus.PAID:
            raise ValueError("Cannot cancel an already paid ticket")
        self.status = TicketStatus.CANCELLED

    def is_paid(self) -> bool:
        return self.status == TicketStatus.PAID

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Ticket):
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    def __repr__(self) -> str:
        return f"Ticket(id={self.id[:8]}, plate={self.vehicle.license_plate}, status={self.status.value})"
