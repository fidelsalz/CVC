"""
Dependency Injection - Factory Functions

Creates instances of adapters and handlers for injection into hexagons.

Responsibilities:
- Create adapter instances (CSV, Database, Cache, etc.)
- Instantiate handler/use case classes with dependencies
- Manage adapter lifecycle (connect, disconnect)

This is where the Orchestrator Agent controls what implementations are used.
"""

import logging

from adapters.inbound.power_reading_csv_adapter import PowerReadingCSVAdapter
from hexagon_readings.application.use_cases.handlers.import_power_readings_handler import (
    ImportPowerReadingsHandler,
)

logger = logging.getLogger(__name__)


def create_power_reading_csv_adapter(file_path: str) -> PowerReadingCSVAdapter:
    """
    Create a CSV adapter for reading power measurements.

    Args:
        file_path: Path to CSV file

    Returns:
        PowerReadingCSVAdapter instance
    """
    logger.info(f"Creating PowerReadingCSVAdapter for {file_path}")
    return PowerReadingCSVAdapter(file_path=file_path)


def create_import_power_readings_handler(
    csv_adapter: PowerReadingCSVAdapter,
) -> ImportPowerReadingsHandler:
    """
    Create the import power readings use case handler.

    Args:
        csv_adapter: PowerReadingInputPort implementation

    Returns:
        ImportPowerReadingsHandler instance
    """
    logger.info("Creating ImportPowerReadingsHandler")
    return ImportPowerReadingsHandler(input_port=csv_adapter)
