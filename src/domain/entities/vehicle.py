from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4

from src.domain.value_objects import VehicleType


@dataclass
class Vehicle:
    license_plate: str           # natural identity — unique in the real world
    vehicle_type: VehicleType
    owner_name: str
    owner_contact: str
    id: str = field(default_factory=lambda: str(uuid4()))  # surrogate identity for DB
    created_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self):
        if not self.license_plate or not self.license_plate.strip():
            raise ValueError("License plate cannot be empty")

    # Entities are equal by identity, not by attribute values
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Vehicle):
            return False
        return self.license_plate == other.license_plate

    def __hash__(self) -> int:
        return hash(self.license_plate)

    def __repr__(self) -> str:
        return f"Vehicle({self.license_plate}, {self.vehicle_type.value})"
