"""
Inbound adapters for the meter reading system.

These adapters implement the inbound ports, providing concrete implementations
for different data sources (CSV, REST API, Kafka, etc.).

Available adapters:
- PowerReadingCSVAdapter: CSV file adapter for power readings
- VIReadingCSVAdapter: CSV file adapter for VI readings
"""

from .power_reading_csv_adapter import PowerReadingCSVAdapter
from .vi_reading_csv_adapter import VIReadingCSVAdapter

__all__ = [
    "PowerReadingCSVAdapter",
    "VIReadingCSVAdapter",
]
