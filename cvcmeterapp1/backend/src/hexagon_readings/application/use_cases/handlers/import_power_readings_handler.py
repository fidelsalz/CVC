"""
Import Power Readings Use Case Handler

Implements the business logic for importing power readings from a CSV file.
Orchestrates between the input adapter (CSV) and processing logic.

Business Flow:
1. Receive import command with file path
2. Connect to input adapter
3. Stream readings from adapter (single or batch mode)
4. Process each reading (transform, validate, log)
5. Collect statistics (total read, errors)
6. Return import result summary

This use case demonstrates:
- Async/await patterns for I/O operations
- Error handling and graceful recovery
- Batch vs. single processing
- Stream consumption patterns
"""

import logging
from typing import Optional

from ports.inbound.power_reading_input_port import (
    PowerReadingInputPort,
    PowerReadingReceiveError,
)
from ports.models import PowerReading

from hexagon_readings.application.dto.power_reading_dto import PowerReadingDTO
from hexagon_readings.application.mappers.power_reading_mapper import PowerReadingMapper
from hexagon_readings.application.use_cases.commands.import_power_readings_command import (
    ImportPowerReadingsCommand,
)

logger = logging.getLogger(__name__)


class ImportPowerReadingsResult:
    """
    Result of power readings import operation.

    Attributes:
        total_readings: Total number of readings imported
        successful_readings: Number of readings processed successfully
        failed_readings: Number of readings that failed
        errors: List of error messages encountered
        is_success: Whether import completed successfully (failed_readings == 0)
    """

    def __init__(self):
        self.total_readings = 0
        self.successful_readings = 0
        self.failed_readings = 0
        self.errors = []

    @property
    def is_success(self) -> bool:
        """True if no errors occurred during import"""
        return self.failed_readings == 0

    def __str__(self) -> str:
        return (
            f"ImportPowerReadingsResult("
            f"total={self.total_readings}, "
            f"successful={self.successful_readings}, "
            f"failed={self.failed_readings}, "
            f"success={self.is_success})"
        )


class ImportPowerReadingsHandler:
    """
    Handles ImportPowerReadingsCommand.

    Streams power readings from an input port (CSV adapter) and processes them.
    Supports both single-read and batch-read modes for flexibility.

    Dependencies (injected):
        input_port: PowerReadingInputPort implementation (CSV adapter, API adapter, etc.)

    Usage:
        handler = ImportPowerReadingsHandler(csv_adapter)
        command = ImportPowerReadingsCommand(
            file_path="data/power_readings.csv",
            batch_size=500
        )
        result = await handler.handle(command)
        print(f"Imported {result.successful_readings} readings")
    """

    def __init__(self, input_port: PowerReadingInputPort):
        """
        Initialize handler with input port.

        Args:
            input_port: Implementation of PowerReadingInputPort
                       (typically PowerReadingCSVAdapter)
        """
        self.input_port = input_port
        logger.debug(f"ImportPowerReadingsHandler initialized with {input_port}")

    async def handle(self, command: ImportPowerReadingsCommand) -> ImportPowerReadingsResult:
        """
        Execute the import power readings command.

        Streams readings from input port and processes them. Handles errors
        gracefully, collecting statistics for result summary.

        Args:
            command: ImportPowerReadingsCommand with file_path and options

        Returns:
            ImportPowerReadingsResult with statistics and error details

        Behavior:
            - Connects to input port
            - Streams readings in batches (or singles if batch_size=1)
            - Respects max_readings limit if specified
            - Logs progress if verbose=True
            - Catches and logs errors without stopping import
            - Disconnects gracefully on completion
        """
        result = ImportPowerReadingsResult()

        try:
            # Connect to input port
            await self.input_port.connect()
            logger.info(f"Connected to input port, starting import from {command.file_path}")

            if command.verbose:
                logger.info(f"Import options: batch_size={command.batch_size}, max_readings={command.max_readings}")

            # Stream readings in batch mode
            await self._import_in_batches(command, result)

            logger.info(
                f"Import completed: total={result.total_readings}, "
                f"successful={result.successful_readings}, "
                f"failed={result.failed_readings}"
            )

        except Exception as e:
            error_msg = f"Import failed with exception: {e}"
            logger.error(error_msg)
            result.errors.append(error_msg)

        finally:
            # Always disconnect
            try:
                await self.input_port.disconnect()
                logger.debug("Disconnected from input port")
            except Exception as e:
                logger.warning(f"Error during disconnect: {e}")

        return result

    async def _import_in_batches(
        self, command: ImportPowerReadingsCommand, result: ImportPowerReadingsResult
    ) -> None:
        """
        Import readings using batch mode (more efficient than single reads).

        Args:
            command: Import command with batch size and limits
            result: Result object to accumulate statistics
        """
        while True:
            # Check max_readings limit
            if command.max_readings and result.total_readings >= command.max_readings:
                if command.verbose:
                    logger.info(f"Reached max_readings limit: {command.max_readings}")
                break

            # Calculate how many readings to request
            remaining = None
            if command.max_readings:
                remaining = command.max_readings - result.total_readings

            limit = command.batch_size
            if remaining and remaining < limit:
                limit = remaining

            # Receive batch
            try:
                batch = await self.input_port.receive_batch(limit=limit)

                # Check for stream exhaustion
                if not batch:
                    if command.verbose:
                        logger.info("Stream exhausted, import complete")
                    break

                # Process batch
                for reading in batch:
                    try:
                        dto = PowerReadingMapper.to_dto(reading)
                        await self._process_reading(dto, command.verbose)
                        result.successful_readings += 1
                    except Exception as e:
                        error_msg = f"Error processing reading at row {reading.sr}: {e}"
                        logger.error(error_msg)
                        result.errors.append(error_msg)
                        result.failed_readings += 1

                result.total_readings += len(batch)

                if command.verbose:
                    logger.info(
                        f"Processed batch: {len(batch)} readings, "
                        f"total so far: {result.total_readings}"
                    )

            except PowerReadingReceiveError as e:
                error_msg = f"Error receiving batch: {e}"
                logger.error(error_msg)
                result.errors.append(error_msg)
                # Continue to next batch, don't stop on single batch error
                continue

    async def _process_reading(self, dto: PowerReadingDTO, verbose: bool = False) -> None:
        """
        Process a single power reading.

        This is a simple implementation that just logs the reading.
        In production, this would validate, persist, or aggregate the reading.

        Args:
            dto: PowerReadingDTO to process
            verbose: Whether to log detailed information

        Raises:
            Exception: If processing fails (caught by caller)
        """
        if verbose:
            logger.debug(
                f"Processing reading: sr={dto.sr}, timestamp={dto.timestamp}, "
                f"p_imported={dto.p_imported}kW, p_exported={dto.p_exported}kW"
            )

        # TODO: Add business logic here
        # - Validate reading against business rules
        # - Persist to repository
        # - Publish events
        # - Check for anomalies
        # etc.

    async def import_single_reads(
        self, command: ImportPowerReadingsCommand, result: ImportPowerReadingsResult
    ) -> None:
        """
        Alternative import method using single reads (slower but simpler).

        Only used if batch_size=1. Demonstrates single-read streaming pattern.

        Args:
            command: Import command
            result: Result object to accumulate statistics
        """
        while True:
            # Check max_readings limit
            if command.max_readings and result.total_readings >= command.max_readings:
                break

            # Receive single reading
            try:
                reading = await self.input_port.receive_reading()

                # Check for stream exhaustion
                if reading is None:
                    break

                # Process reading
                try:
                    dto = PowerReadingMapper.to_dto(reading)
                    await self._process_reading(dto, command.verbose)
                    result.successful_readings += 1
                except Exception as e:
                    logger.error(f"Error processing reading at row {reading.sr}: {e}")
                    result.failed_readings += 1

                result.total_readings += 1

            except PowerReadingReceiveError as e:
                logger.error(f"Error receiving reading: {e}")
                result.failed_readings += 1
                continue
