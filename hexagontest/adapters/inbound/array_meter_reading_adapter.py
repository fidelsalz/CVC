"""
Hexagon Architecture - Inbound Adapter
Adapter that reads meter readings from an array data source
"""

from datetime import datetime
from typing import List

from ports import MeterReading, MeterReadingInputPort


# Fixed meter reading data - this is list of dictionaries is our data source (simulates a CSV, API, database, etc.)
METER_READINGS_DATA = [
    {"meter_id": "METER-001", "i1": 4.1, "i2": 4.5, "i3": 5.0, "timestamp": "2024-10-27 08:30:00"},
    {"meter_id": "METER-002", "i1": 4.3, "i2": 4.4, "i3": 3.9, "timestamp": "2024-10-27 09:15:00"},
    {"meter_id": "METER-003", "i1": 5.3, "i2": 5.5, "i3": 6.0, "timestamp": "2024-10-27 10:45:00"},
    {"meter_id": "METER-004", "i1": 4.7, "i2": 4.8, "i3": 4.4, "timestamp": "2024-10-27 11:20:00"},
]


class ArrayMeterReadingAdapter(MeterReadingInputPort):
    """
    Input adapter that reads meter readings from an array.

    This adapter acts as a bridge between the external data source (array)
    and the application core through the MeterReadingInputPort interface.
    """

    def __init__(self, data: List[dict]):
        """
        Initialize adapter with meter reading data

        Args:
            data: List of dictionaries containing meter reading information
        """
        self.data = data

    def process_reading(self, reading: MeterReading) -> None:
        """
        Process a single meter reading from the data source

        Args:
            reading: MeterReading to process

        Raises:
            ValueError: If reading data is invalid
        """
        if not reading.meter_id:
            raise ValueError("Meter ID cannot be empty")

        if not all(isinstance(v, (int, float)) for v in [reading.i1, reading.i2, reading.i3]):
            raise ValueError("Current values (i1, i2, i3) must be numeric")

    def get_all_readings(self) -> List[MeterReading]:
        """
        Convert array data into MeterReading objects

        Returns:
            List of MeterReading objects from the data source
        """
        readings: List[MeterReading] = []

        for item in self.data:
            reading = MeterReading(
                meter_id=item["meter_id"],
                i1=item["i1"],
                i2=item["i2"],
                i3=item["i3"],
                timestamp=datetime.strptime(item["timestamp"], "%Y-%m-%d %H:%M:%S")
            )
            readings.append(reading)
            print(readings)

        return readings
