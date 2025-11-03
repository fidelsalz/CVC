"""
Hexagon Architecture - Data Models
Shared DTOs used across ports and adapters
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class MeterReading:
    """Data transfer object for meter readings"""
    meter_id: str
    i1: float
    i2: float
    i3: float
    timestamp: datetime
