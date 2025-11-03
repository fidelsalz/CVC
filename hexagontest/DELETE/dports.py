"""
Hexagon Architecture - Ports Layer
Port definitions for meter reading consumption
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class MeterReading:
    """Data transfer object for meter readings"""
    meter_id: str
    i1: float
    i2: float
    i3: float
    timestamp: datetime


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


class MeterReadingNotificationPort(ABC):
    """Output port for notifying about meter readings"""

    @abstractmethod
    def notify_reading_received(self, reading: MeterReading) -> None:
        """
        Send notification that a meter reading was received

        Args:
            reading: MeterReading that was received
        """
        pass

    @abstractmethod
    def notify_anomaly(self, reading: MeterReading, reason: str) -> None:
        """
        Send notification about an anomaly in meter reading

        Args:
            reading: MeterReading with anomaly
            reason: Description of the anomaly
        """
        pass
