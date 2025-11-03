"""
Voltage and Current Reading Input Port

Defines the contract for receiving voltage and current readings from external sources.
This is a driven port (inbound) that the hexagon depends on to receive
electrical measurement data from IoT meters or other data sources.
"""

from abc import ABC, abstractmethod
from typing import Optional

from ports.models import VIReadings


class VIReadingReceiveError(Exception):
    """Raised when voltage/current reading cannot be received or processed"""
    pass


class VIReadingInputPort(ABC):
    """
    Receives voltage and current readings from external measurement sources.

    Business Purpose:
        Abstracts the data source for electrical measurements (V1, V2, V3, I, I1, I2, I3, FP)
        from the hexagon. External systems deliver electrical data continuously;
        this port handles that inbound flow.

    This port abstracts VI reading ingestion from technology (APIs, message queues,
    databases, files, etc.). The hexagon depends on implementations that fetch
    readings and deliver them into the system.

    Adapters implementing this port:
    - REST API adapter (HTTP endpoints receiving meter data)
    - Message queue adapter (Kafka, RabbitMQ consuming VI readings)
    - CSV file adapter (batch reading from exported files)
    - Direct database adapter (legacy data import)
    """

    @abstractmethod
    async def receive_reading(self) -> Optional[VIReadings]:
        """
        Receive a single voltage and current reading from the source.

        Retrieves the next available VI reading from the external source.
        Blocks until a reading is available or the stream ends.

        Returns:
            VIReadings: The next VI reading, or None if stream is exhausted
                        (end of file, connection closed, subscription terminated)

        Raises:
            VIReadingReceiveError: If reading cannot be received or parsed
                (malformed data, connection failure, timeout, etc.)

        Contract:
            - Non-blocking for implementations using async I/O
            - Handles partial/malformed data gracefully (raises VIReadingReceiveError)
            - Returns readings in the order they arrived at the source
            - Guarantees all readings are returned exactly once (no duplicates)
            - Timestamp is always UTC or source timezone (must be documented)
            - Power factor is normalized to 0.0-1.0 range
        """
        pass

    @abstractmethod
    async def receive_batch(self, limit: int = 100) -> list[VIReadings]:
        """
        Receive multiple voltage and current readings from the source.

        Fetches up to `limit` readings from the external source in a single call.
        Useful for batch processing to improve throughput.

        Args:
            limit: Maximum number of readings to receive (default 100, max 1000)

        Returns:
            List of VIReadings objects (0 to limit items). Empty list means
            stream is exhausted.

        Raises:
            VIReadingReceiveError: If batch cannot be received or parsed

        Contract:
            - Returns at most `limit` readings
            - Does not block indefinitely; implements reasonable timeout
            - Returns fewer than `limit` if stream ends before reaching limit
            - Empty list indicates stream exhaustion, not an error
            - All readings in batch are in source order (no reordering)
            - Idempotent: calling again after empty list returns empty
        """
        pass
