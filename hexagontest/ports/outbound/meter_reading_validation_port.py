"""
Hexagon Architecture - Outbound Port
Port for validating meter readings
"""

from abc import ABC, abstractmethod

from ports.models import MeterReading


class MeterReadingValidationPort(ABC):
    """Output port for validating meter readings"""

    @abstractmethod
    def validate(self, reading: MeterReading) -> bool:
        """
        Validate meter reading data

        Args:
            reading: MeterReading to validate

        Returns:
            True if reading is valid, False otherwise
        """
        pass
