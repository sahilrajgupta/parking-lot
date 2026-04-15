from enum import Enum


class TicketStatus(Enum):
    ACTIVE = "active"        # vehicle is parked
    PAID = "paid"            # payment done, vehicle can exit
    CANCELLED = "cancelled"
