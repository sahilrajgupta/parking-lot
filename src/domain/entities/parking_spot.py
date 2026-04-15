from dataclasses import dataclass, field
from uuid import uuid4

from src.domain.value_objects import SpotType, SpotStatus, VehicleType


# Maps which vehicle types are allowed in which spot type
COMPATIBLE_VEHICLES: dict[SpotType, list[VehicleType]] = {
    SpotType.COMPACT: [VehicleType.MOTORCYCLE],
    SpotType.STANDARD: [VehicleType.CAR],
    SpotType.LARGE: [VehicleType.TRUCK, VehicleType.CAR],  # large spots fit cars too
}


@dataclass
class ParkingSpot:
    floor: int
    spot_number: str             # e.g. "A-12"
    spot_type: SpotType
    id: str = field(default_factory=lambda: str(uuid4()))
    status: SpotStatus = SpotStatus.AVAILABLE

    def is_available(self) -> bool:
        return self.status == SpotStatus.AVAILABLE

    def can_fit(self, vehicle_type: VehicleType) -> bool:
        return vehicle_type in COMPATIBLE_VEHICLES[self.spot_type]

    def assign(self) -> None:
        """Mark spot as occupied when a vehicle parks."""
        if not self.is_available():
            raise ValueError(
                f"Spot {self.spot_number} is not available (status: {self.status.value})"
            )
        self.status = SpotStatus.OCCUPIED

    def reserve(self) -> None:
        """Hold spot for an advance reservation."""
        if not self.is_available():
            raise ValueError(
                f"Spot {self.spot_number} cannot be reserved (status: {self.status.value})"
            )
        self.status = SpotStatus.RESERVED

    def release(self) -> None:
        """Free the spot when a vehicle exits."""
        self.status = SpotStatus.AVAILABLE

    def set_maintenance(self) -> None:
        self.status = SpotStatus.MAINTENANCE

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ParkingSpot):
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    def __repr__(self) -> str:
        return f"ParkingSpot(floor={self.floor}, spot={self.spot_number}, type={self.spot_type.value}, status={self.status.value})"
