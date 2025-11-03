"""
Hexagon Architecture - Outbound Port
Port for notifying about meter readings
"""

from abc import ABC, abstractmethod

from ports.models import MeterReading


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
