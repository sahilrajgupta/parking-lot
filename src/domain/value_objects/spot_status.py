from enum import Enum


class SpotStatus(Enum):
    AVAILABLE = "available"
    OCCUPIED = "occupied"
    RESERVED = "reserved"      # held by an advance booking
    MAINTENANCE = "maintenance"
