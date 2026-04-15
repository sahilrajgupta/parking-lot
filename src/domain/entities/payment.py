from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4

from src.domain.value_objects import PaymentStatus, PaymentMethod, Money


@dataclass
class Payment:
    ticket_id: str               # reference to Ticket (by ID, not the object — avoids deep coupling)
    amount: Money
    method: PaymentMethod
    id: str = field(default_factory=lambda: str(uuid4()))
    status: PaymentStatus = PaymentStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: datetime | None = None
    transaction_ref: str | None = None   # external gateway reference (e.g. Stripe charge ID)

    def complete(self, transaction_ref: str) -> None:
        """Mark payment as successful after gateway confirms."""
        if self.status != PaymentStatus.PENDING:
            raise ValueError(f"Cannot complete payment with status: {self.status.value}")
        self.status = PaymentStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        self.transaction_ref = transaction_ref

    def fail(self) -> None:
        if self.status != PaymentStatus.PENDING:
            raise ValueError(f"Cannot fail payment with status: {self.status.value}")
        self.status = PaymentStatus.FAILED

    def refund(self) -> None:
        if self.status != PaymentStatus.COMPLETED:
            raise ValueError("Only completed payments can be refunded")
        self.status = PaymentStatus.REFUNDED

    def is_successful(self) -> bool:
        return self.status == PaymentStatus.COMPLETED

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Payment):
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    def __repr__(self) -> str:
        return f"Payment(id={self.id[:8]}, amount={self.amount}, method={self.method.value}, status={self.status.value})"
