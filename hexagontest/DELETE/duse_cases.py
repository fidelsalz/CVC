"""
Hexagon Architecture - Application Core (Use Cases)
Core business logic independent of adapters
"""

from typing import List

from ports import MeterReading, MeterReadingInputPort


class MeterReadingUseCase:
    """
    Core use case for consuming and processing meter readings.

    This class depends on MeterReadingInputPort (the port, not a concrete adapter).
    This is dependency injection - the adapter is injected, not hardcoded.
    """

    def __init__(self, input_port: MeterReadingInputPort):
        """
        Initialize use case with an input port adapter

        Args:
            input_port: Implementation of MeterReadingInputPort (e.g., ArrayMeterReadingAdapter)
        """
        self.input_port = input_port

    def consume_readings(self, readings: List[MeterReading]) -> None:
        """
        Process a list of meter readings

        Args:
            readings: List of MeterReading objects to process
        """
        for reading in readings:
            self._process_single_reading(reading)

    def _process_single_reading(self, reading: MeterReading) -> None:
        """
        Process a single meter reading

        Args:
            reading: MeterReading to process
        """
        # Validate through port
        self.input_port.process_reading(reading)

        # Calculate average current
        average_current = (reading.i1 + reading.i2 + reading.i3) / 3

        # Core business logic
        print(
            f"✓ Processed: {reading.meter_id} | "
            f"i1={reading.i1}, i2={reading.i2}, i3={reading.i3} | "
            f"Avg={average_current:.2f}A | "
            f"Time={reading.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"
        )
