"""
ImportPowerReadingsCommand

Command to import power readings from a source (CSV file, API, etc).
Represents the user intent: "Load power readings into the system".
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class ImportPowerReadingsCommand:
    """
    Command to import power readings from a CSV file.

    This command represents the intent to bulk-import power readings
    from a data source. The actual I/O is handled by the adapter
    injected into the handler.

    Attributes:
        file_path: Path to the CSV file containing power readings
        batch_size: Number of readings to process per batch (default: 100)
        verbose: Whether to log detailed progress (default: False)
        max_readings: Optional limit on number of readings to import (default: None)
    """

    file_path: str
    batch_size: int = 100
    verbose: bool = False
    max_readings: Optional[int] = None

    def __str__(self) -> str:
        return (
            f"ImportPowerReadingsCommand(file_path={self.file_path}, "
            f"batch_size={self.batch_size}, verbose={self.verbose}, "
            f"max_readings={self.max_readings})"
        )
