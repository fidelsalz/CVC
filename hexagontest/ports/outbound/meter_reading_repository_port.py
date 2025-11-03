"""
Hexagon Architecture - Outbound Port
Port for persisting meter readings
"""

from abc import ABC, abstractmethod
from typing import Optional

from ports.models import MeterReading


class MeterReadingRepositoryPort(ABC):
    """Output port for persisting meter readings"""

    @abstractmethod
    def save(self, reading: MeterReading) -> None:
        """
        Save a meter reading to persistent storage

        Args:
            reading: MeterReading to persist

        Raises:
            IOError: If save operation fails
        """
        pass

    @abstractmethod
    def get_by_id(self, meter_id: str) -> Optional[MeterReading]:
        """
        Retrieve the latest reading for a meter

        Args:
            meter_id: Unique meter identifier

        Returns:
            MeterReading if found, None otherwise
        """
        pass
