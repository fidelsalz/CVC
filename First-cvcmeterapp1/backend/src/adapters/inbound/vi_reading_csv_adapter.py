"""
VIReadingCSVAdapter - Implements VIReadingInputPort

This adapter reads voltage and current readings from a CSV file. It provides
streaming access to electrical measurement data (voltages, currents, power factor)
from CSV files.

Key features:
- Async streaming reads from CSV
- Batch processing support
- Stream exhaustion handling (returns None/empty list)
- Power factor normalization to 0.0-1.0 range
- Error conversion to business exceptions

Configuration:
- file_path: Path to CSV file containing VI readings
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

from ports.inbound.vi_reading_input_port import (
    VIReadingInputPort,
    VIReadingReceiveError,
)
from ports.models import VIReadings

logger = logging.getLogger(__name__)


class VIReadingCSVAdapter(VIReadingInputPort):
    """
    CSV file adapter for voltage/current reading input.

    Reads VI readings from a CSV file line-by-line, parsing each row
    into a VIReadings object. Normalizes power factor to 0.0-1.0 range.
    Handles stream exhaustion and errors gracefully.
    """

    def __init__(
        self,
        file_path: str,
        encoding: str = "utf-8",
        timeout: float = 30.0,
    ):
        """
        Initialize VIReadingCSVAdapter.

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

        logger.debug(f"VIReadingCSVAdapter initialized with file: {self.file_path}")

    async def connect(self) -> None:
        """
        Open the CSV file and prepare for reading.

        Raises:
            VIReadingReceiveError: If file cannot be opened
        """
        try:
            if self._file is not None:
                self._file.close()

            self._file = open(self.file_path, "r", encoding=self.encoding)
            self._reader = csv.DictReader(self._file)

            if self._reader.fieldnames is None:
                raise VIReadingReceiveError("CSV file is empty or has no header")

            self._exhausted = False
            self._current_row = 0
            logger.info(f"Connected to CSV file: {self.file_path}")

        except FileNotFoundError as e:
            raise VIReadingReceiveError(f"CSV file not found: {self.file_path}") from e
        except Exception as e:
            raise VIReadingReceiveError(
                f"Failed to open CSV file: {str(e)}"
            ) from e

    async def disconnect(self) -> None:
        """Close the CSV file and clean up resources."""
        if self._file:
            self._file.close()
            self._file = None
            self._reader = None
            logger.info("Disconnected from CSV file")

    async def receive_reading(self) -> Optional[VIReadings]:
        """
        Retrieve the next voltage/current reading from the CSV file.

        Returns:
            VIReadings: The next reading in sequence
            None: Stream is exhausted (end of file)

        Raises:
            VIReadingReceiveError: If reading cannot be parsed or received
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
            raise VIReadingReceiveError(
                f"Read timeout after {self.timeout}s"
            ) from e
        except VIReadingReceiveError:
            raise
        except Exception as e:
            raise VIReadingReceiveError(
                f"Failed to read VI reading at row {self._current_row}: {str(e)}"
            ) from e

    async def receive_batch(self, limit: int = 100) -> list[VIReadings]:
        """
        Retrieve multiple voltage/current readings from the CSV file.

        Args:
            limit: Maximum readings to retrieve (default: 100, max: 1000)

        Returns:
            list[VIReadings]: 0 to `limit` readings in source order
            Empty list: Stream is exhausted (no more data)

        Raises:
            VIReadingReceiveError: If batch operation fails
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
            raise VIReadingReceiveError(
                f"Batch read timeout after {self.timeout}s (received {len(batch)}/{limit})"
            ) from e
        except VIReadingReceiveError:
            raise
        except Exception as e:
            raise VIReadingReceiveError(
                f"Failed to read VI batch at row {self._current_row}: {str(e)}"
            ) from e

    def _parse_row(self, row: dict) -> VIReadings:
        """
        Parse a CSV row into a VIReadings object.

        Args:
            row: Dictionary from csv.DictReader

        Returns:
            VIReadings: Parsed reading object

        Raises:
            VIReadingReceiveError: If row cannot be parsed
        """
        try:
            # Handle various column name variations
            sr = int(row.get("sr", "").strip())

            # Timestamp can be "timestamp" or "time"
            timestamp_str = row.get("timestamp") or row.get("time")
            timestamp_str = timestamp_str.strip() if timestamp_str else ""

            # Profile can be "profile", "perfil2", etc.
            profile = None
            for key in row.keys():
                if key and "profile" in key.lower() or "perfil" in key.lower():
                    profile = row.get(key, "").strip()
                    break
            if profile is None:
                profile = ""

            # Voltage and current values
            v1 = float((row.get("v1", "0") or "0").strip())
            v2 = float((row.get("v2", "0") or "0").strip())
            v3 = float((row.get("v3", "0") or "0").strip())
            i = float((row.get("i", "0") or "0").strip())
            i1 = float((row.get("i1", "0") or "0").strip())
            i2 = float((row.get("i2", "0") or "0").strip())
            i3 = float((row.get("i3", "0") or "0").strip())

            # Power factor (if present), default to 1.0 if missing
            fp_val = row.get("fp") or row.get("fp")
            fp = self._normalize_power_factor(float((fp_val or "1.0").strip()))

            # Parse timestamp (supports ISO format and "YYYY-MM-DD HH:MM:SS" format)
            if "T" in timestamp_str:
                timestamp = datetime.fromisoformat(timestamp_str)
            else:
                timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")

            return VIReadings(
                sr=sr,
                timestamp=timestamp,
                profile=profile,
                v1=v1,
                v2=v2,
                v3=v3,
                i=i,
                i1=i1,
                i2=i2,
                i3=i3,
                fp=fp,
            )

        except (KeyError, ValueError, TypeError) as e:
            raise VIReadingReceiveError(
                f"Failed to parse VI reading at row {self._current_row}: {str(e)}"
            ) from e

    def _normalize_power_factor(self, fp: float) -> float:
        """
        Normalize power factor to 0.0-1.0 range.

        Args:
            fp: Power factor value (may be > 1.0 from some sources)

        Returns:
            float: Normalized power factor (0.0-1.0)
        """
        # Clamp to 0.0-1.0 range
        return max(0.0, min(1.0, fp))

    async def __aenter__(self):
        """Async context manager entry."""
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.disconnect()
