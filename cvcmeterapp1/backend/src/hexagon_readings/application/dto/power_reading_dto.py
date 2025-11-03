"""
Power Reading Data Transfer Object

Carries power reading data through the application layer.
Decouples the presentation from domain models.
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class PowerReadingDTO:
    """
    Data transfer object for power readings.

    Attributes:
        sr: Sequence/row number from source
        timestamp: Reading timestamp
        profile: Meter status/profile string
        p_imported: Active power imported (kW)
        q_imported: Reactive power imported (kVAR)
        p_exported: Active power exported (kW)
        q_exported: Reactive power exported (kVAR)
    """

    sr: int
    timestamp: datetime
    profile: str
    p_imported: float
    q_imported: float
    p_exported: float
    q_exported: float

    def __str__(self) -> str:
        return (
            f"PowerReadingDTO(sr={self.sr}, timestamp={self.timestamp}, "
            f"profile={self.profile}, p_imported={self.p_imported}, "
            f"q_imported={self.q_imported}, p_exported={self.p_exported}, "
            f"q_exported={self.q_exported})"
        )
