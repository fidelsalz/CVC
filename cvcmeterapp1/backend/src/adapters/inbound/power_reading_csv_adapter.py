"""
PowerReadingCSVAdapter - Implements PowerReadingInputPort

This adapter reads power readings from a CSV file. It provides streaming
access to power measurement data (active/reactive power, imported/exported)
from CSV files.

Key features:
- Async streaming reads from CSV
- Batch processing support
- Stream exhaustion handling (returns None/empty list)
- Error conversion to business exceptions

Configuration:
- file_path: Path to CSV file containing power readings
- encoding: File encoding (default: 'utf-8')
- timeout: Read timeout in seconds (default: 30)

Performance characteristics:
- Single reads: <10ms per reading
- Batch reads: <100ms for 100 readings
- Memory: Constant (streaming, not loading entire file)
"""

import asyncio
import csv
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from ports.inbound.power_reading_input_port import (
    PowerReadingInputPort,
    PowerReadingReceiveError,
)
from ports.models import PowerReading

logger = logging.getLogger(__name__)


class PowerReadingCSVAdapter(PowerReadingInputPort):
    """
    CSV file adapter for power reading input.

    Reads power readings from a CSV file line-by-line, parsing each row
    into a PowerReading object. Handles stream exhaustion and errors gracefully.
    """

    def __init__(
        self,
        file_path: str,
        encoding: str = "utf-8",
        timeout: float = 30.0,
    ):
        """
        Initialize PowerReadingCSVAdapter.

        Args:
            file_path: Path to CSV file (absolute or relative)
            encoding: File encoding (default: utf-8)
            timeout: Read operation timeout in seconds (default: 30)

        Raises:
            ValueError: If file_path is empty or invalid
        """
        if not file_path:
            raise ValueError("file_path cannot be empty")

        self.file_path = Path(file_path)
        self.encoding = encoding
        self.timeout = timeout

        self._file = None
        self._reader = None
        self._exhausted = False
        self._current_row = 0

        logger.debug(
            f"PowerReadingCSVAdapter initialized with file: {self.file_path}"
        )

    async def connect(self) -> None:
        """
        Open the CSV file and prepare for reading.

        Raises:
            PowerReadingReceiveError: If file cannot be opened
        """
        try:
            if self._file is not None:
                self._file.close()

            self._file = open(self.file_path, "r", encoding=self.encoding)
            self._reader = csv.DictReader(self._file)

            if self._reader.fieldnames is None:
                raise PowerReadingReceiveError("CSV file is empty or has no header")

            self._exhausted = False
            self._current_row = 0
            logger.info(f"Connected to CSV file: {self.file_path}")

        except FileNotFoundError as e:
            raise PowerReadingReceiveError(f"CSV file not found: {self.file_path}") from e
        except Exception as e:
            raise PowerReadingReceiveError(
                f"Failed to open CSV file: {str(e)}"
            ) from e

    async def disconnect(self) -> None:
        """Close the CSV file and clean up resources."""
        if self._file:
            self._file.close()
            self._file = None
            self._reader = None
            logger.info("Disconnected from CSV file")

    async def receive_reading(self) -> Optional[PowerReading]:
        """
        Retrieve the next power reading from the CSV file.

        Returns:
            PowerReading: The next reading in sequence
            None: Stream is exhausted (end of file)

        Raises:
            PowerReadingReceiveError: If reading cannot be parsed or received
        """
        if self._exhausted:
            return None

        try:
            async with asyncio.timeout(self.timeout):
                if self._reader is None:
                    await self.connect()

                row = next(self._reader, None)
                if row is None:
                    self._exhausted = True
                    logger.debug("CSV stream exhausted (end of file)")
                    return None

                self._current_row += 1
                return self._parse_row(row)

        except asyncio.TimeoutError as e:
            raise PowerReadingReceiveError(
                f"Read timeout after {self.timeout}s"
            ) from e
        except PowerReadingReceiveError:
            raise
        except Exception as e:
            raise PowerReadingReceiveError(
                f"Failed to read power reading at row {self._current_row}: {str(e)}"
            ) from e

    async def receive_batch(self, limit: int = 100) -> list[PowerReading]:
        """
        Retrieve multiple power readings from the CSV file.

        Args:
            limit: Maximum readings to retrieve (default: 100, max: 1000)

        Returns:
            list[PowerReading]: 0 to `limit` readings in source order
            Empty list: Stream is exhausted (no more data)

        Raises:
            PowerReadingReceiveError: If batch operation fails
        """
        if self._exhausted:
            return []

        # Enforce max limit
        limit = min(limit, 1000)

        batch = []

        try:
            async with asyncio.timeout(self.timeout):
                if self._reader is None:
                    await self.connect()

                for _ in range(limit):
                    row = next(self._reader, None)
                    if row is None:
                        self._exhausted = True
                        logger.debug(
                            f"CSV stream exhausted after {len(batch)} readings in batch"
                        )
                        break

                    self._current_row += 1
                    reading = self._parse_row(row)
                    batch.append(reading)

                return batch

        except asyncio.TimeoutError as e:
            raise PowerReadingReceiveError(
                f"Batch read timeout after {self.timeout}s (received {len(batch)}/{limit})"
            ) from e
        except PowerReadingReceiveError:
            raise
        except Exception as e:
            raise PowerReadingReceiveError(
                f"Failed to read power batch at row {self._current_row}: {str(e)}"
            ) from e

    def _parse_row(self, row: dict) -> PowerReading:
        """
        Parse a CSV row into a PowerReading object.

        Args:
            row: Dictionary from csv.DictReader

        Returns:
            PowerReading: Parsed reading object

        Raises:
            PowerReadingReceiveError: If row cannot be parsed
        """
        try:
            # Handle various column name variations
            sr = int(row.get("sr", "").strip())

            # Timestamp can be "timestamp" or "time"
            timestamp_str = row.get("timestamp") or row.get("time")
            timestamp_str = timestamp_str.strip() if timestamp_str else ""

            # Profile can be "profile", "profile1", etc.
            profile = None
            for key in row.keys():
                if key and "profile" in key.lower():
                    profile = row.get(key, "").strip()
                    break
            if profile is None:
                profile = ""

            # Power values can have "p_imported" or "P-imported", etc.
            p_imported_val = row.get("p_imported") or row.get("P-imported")
            p_imported = float((p_imported_val or "0").strip())

            q_imported_val = row.get("q_imported") or row.get("Q-imported")
            q_imported = float((q_imported_val or "0").strip())

            p_exported_val = row.get("p_exported") or row.get("P-exported")
            p_exported = float((p_exported_val or "0").strip())

            q_exported_val = row.get("q_exported") or row.get("Q-exported")
            q_exported = float((q_exported_val or "0").strip())

            # Parse timestamp (supports ISO format and "YYYY-MM-DD HH:MM:SS" format)
            if "T" in timestamp_str:
                timestamp = datetime.fromisoformat(timestamp_str)
            else:
                timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")

            return PowerReading(
                sr=sr,
                timestamp=timestamp,
                profile=profile,
                p_imported=p_imported,
                q_imported=q_imported,
                p_exported=p_exported,
                q_exported=q_exported,
            )

        except (KeyError, ValueError, TypeError) as e:
            raise PowerReadingReceiveError(
                f"Failed to parse power reading at row {self._current_row}: {str(e)}"
            ) from e

    async def __aenter__(self):
        """Async context manager entry."""
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.disconnect()
