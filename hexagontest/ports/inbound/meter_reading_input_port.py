"""
meter_reading_input_port.py
Hexagon Architecture - Inbound Port
Port for consuming meter readings (primary input to the application)
"""

from abc import ABC, abstractmethod

from ports.models import MeterReading


class MeterReadingInputPort(ABC):
    """Input port for consuming meter readings"""

    @abstractmethod
    def process_reading(self, reading: MeterReading) -> None:
        """
        Process a meter reading

        Args:
            reading: MeterReading containing meter data

        Raises:
            ValueError: If reading data is invalid
        """
        pass
