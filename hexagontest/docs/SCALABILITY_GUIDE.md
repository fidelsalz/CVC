# Hexagonal Architecture Scalability Guide

**Document Created:** 2025-10-28
**Last Updated:** 2025-10-28
**Version:** 1.0
**Target Scale:** 1000+ Meter Readings/System

---

## Executive Summary

Your hexagonal architecture is **excellent for scalability**, but the current implementation is **not production-ready** for handling thousands of meters. This guide outlines:

1. **Current limitations** and where they break down
2. **Specific upgrades** needed at each scale tier
3. **Detailed implementation examples** using your existing architecture
4. **Monitoring and validation** strategies
5. **Step-by-step roadmap** to production

---

## Current State Assessment

### Scalability Scorecard

| Metric | Current | 100 Meters | 1000 Meters | 10000 Meters |
|--------|---------|-----------|------------|-------------|
| **Processing Mode** | Sync/Batch | Sync/Batch ⚠️ | Async ✅ | Async + Distributed ✅ |
| **Latency (ms/reading)** | 100-500 | 100-500 ⚠️ | <10 ✅ | <5 ✅ |
| **Memory Usage** | ~10MB | ~100MB ⚠️ | <1GB ✅ | <2GB/instance ✅ |
| **Storage** | None ❌ | None ❌ | Database ✅ | Distributed DB ✅ |
| **Concurrency** | 1 thread | 1 thread ❌ | 10-100 threads ✅ | 1000+ threads ✅ |
| **Error Recovery** | Fails entire batch ❌ | Fails batch ❌ | Per-reading recovery ✅ | Automatic retry ✅ |
| **Observability** | Print statements | Print statements ⚠️ | Structured logging ✅ | Metrics + Tracing ✅ |

**Legend:** ✅ Ready | ⚠️ Acceptable | ❌ Not Suitable

---

## Part 1: Understanding Current Bottlenecks

### Bottleneck #1: Sequential Processing (CRITICAL)

**File:** `application/meter_reading_use_case.py:28-36`

```python
def consume_readings(self, readings: List[MeterReading]) -> None:
    for reading in readings:  # ◄─ One at a time
        self._process_single_reading(reading)  # Blocks until done
```

**Impact Analysis:**

| Scale | Readings | Time/Reading | Total Time | Status |
|-------|----------|-------------|-----------|--------|
| 10 | 10 | 100ms | 1 second | ✅ OK |
| 100 | 100 | 100ms | 10 seconds | ✅ OK |
| 1000 | 1000 | 100ms | 100 seconds | ❌ UNACCEPTABLE |
| 10000 | 10000 | 100ms | 1000 seconds (16 min) | ❌ CRITICAL |

**Why this fails at scale:**
- System becomes unresponsive
- Real-time readings arrive while processing old ones
- Queue builds up indefinitely
- Memory exhaustion

---

### Bottleneck #2: No Persistent Storage (CRITICAL)

**File:** `main.py` - No repository adapter implementation

```python
# Current: Data exists only in memory
adapter = ArrayMeterReadingAdapter(METER_READINGS_DATA)
readings = adapter.get_all_readings()
use_case.consume_readings(readings)
# Process ends → all data lost
```

**Impact at scale:**
- **No audit trail:** Can't prove reading was received
- **No history:** Can't analyze trends
- **No recovery:** Crash = data loss
- **No compliance:** Electrical data must be archived (legal requirement)

---

### Bottleneck #3: No Real-Time Ingestion (HIGH)

**File:** `adapters/inbound/array_meter_reading_adapter.py`

Current model: Batch processing
```python
readings = adapter.get_all_readings()  # Load all at once
use_case.consume_readings(readings)    # Process batch
# Done
```

**Real-world requirement at scale:**
- Meters send readings continuously: 1 reading/minute → 1000 readings/minute
- System must handle incoming stream, not wait for batch
- Old design assumes: "process once, exit"
- Reality: "process forever, handle backlog"

---

### Bottleneck #4: No Error Handling (HIGH)

**File:** `application/meter_reading_use_case.py:38-57`

```python
def _process_single_reading(self, reading: MeterReading) -> None:
    self.input_port.process_reading(reading)  # ◄─ If fails, entire batch fails
    # ... rest of logic
```

**Failure scenario at 1000 meters:**
```
Reading 1-999: Process fine
Reading 1000: Invalid meter ID
→ Exception raised
→ Entire batch stops
→ 999 readings already processed, but no rollback/recovery
→ System in inconsistent state
```

---

### Bottleneck #5: No Observability (MEDIUM)

**File:** `application/meter_reading_use_case.py:52-57`

```python
print(f"✓ Processed: {reading.meter_id} | ...")  # ◄─ Not suitable for production
```

**Problems at scale:**
- Print statements are lost in logs
- Can't parse/filter for debugging
- No metrics for monitoring
- No way to set alerts

---

## Part 2: Scale-Tiered Implementation Roadmap

### Tier 1: Current State (Up to 100 Meters)

**Suitable For:**
- Development/testing
- Small pilot programs
- Manual batch processing

**Current File Structure:**
```
✓ ports/models.py - Data model defined
✓ ports/inbound/ - Input port defined
✓ ports/outbound/ - Output ports defined
✓ adapters/inbound/array_meter_reading_adapter.py - Works
✗ adapters/outbound/ - Not implemented
✗ main.py - Batch only
```

**What works:**
- Architecture pattern is sound
- Type hints are correct
- Dependency injection works
- Code is testable

**What's missing:**
- Persistence
- Async processing
- Real-time streaming
- Error recovery

---

### Tier 2: Intermediate Scale (100-1000 Meters)

**Requirements:**
- Process ~1000 readings continuously
- Persistent storage required
- Basic error handling

**Upgrades Needed:**

#### A. Add Async Processing

**File:** `application/meter_reading_use_case.py`

```python
import asyncio
import logging
from typing import List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class MeterReadingUseCase:
    """Enhanced use case with async processing support"""

    def __init__(self, input_port, max_concurrent_tasks: int = 10):
        """
        Initialize use case with async support

        Args:
            input_port: Implementation of MeterReadingInputPort
            max_concurrent_tasks: Max readings to process simultaneously
        """
        self.input_port = input_port
        self.max_concurrent_tasks = max_concurrent_tasks
        self.semaphore = asyncio.Semaphore(max_concurrent_tasks)

    async def consume_readings(self, readings: List[MeterReading]) -> None:
        """
        Process readings concurrently with controlled concurrency

        Args:
            readings: List of MeterReading objects to process
        """
        tasks = [
            self._process_single_reading_async(reading)
            for reading in readings
        ]

        # Process with limit on concurrent tasks
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Count successes/failures
        successes = sum(1 for r in results if r is None)
        failures = sum(1 for r in results if isinstance(r, Exception))

        logger.info(f"Batch complete: {successes} processed, {failures} failed")

    async def _process_single_reading_async(
        self, reading: MeterReading
    ) -> Optional[Exception]:
        """
        Process single reading with concurrency limit

        Args:
            reading: MeterReading to process

        Returns:
            None if successful, Exception if failed
        """
        async with self.semaphore:  # Limit concurrent tasks
            try:
                start_time = datetime.now()

                # 1. Validate
                self.input_port.process_reading(reading)

                # 2. Calculate
                average_current = (reading.i1 + reading.i2 + reading.i3) / 3

                # 3. Log with timing
                elapsed_ms = (datetime.now() - start_time).total_seconds() * 1000
                logger.info(
                    f"Processed {reading.meter_id} in {elapsed_ms:.2f}ms | "
                    f"Avg={average_current:.2f}A"
                )

                return None  # Success

            except ValueError as e:
                logger.warning(f"Validation failed for {reading.meter_id}: {e}")
                return e
            except Exception as e:
                logger.error(f"Processing failed for {reading.meter_id}: {e}")
                return e

    # Legacy synchronous method for backward compatibility
    def consume_readings_sync(self, readings: List[MeterReading]) -> None:
        """Backward-compatible sync method (deprecated)"""
        asyncio.run(self.consume_readings(readings))
```

**Usage Example:**

```python
# main.py - Updated for async
import asyncio

async def main():
    print("Processing readings asynchronously...")
    adapter = ArrayMeterReadingAdapter(METER_READINGS_DATA)
    use_case = MeterReadingUseCase(adapter, max_concurrent_tasks=10)

    readings = adapter.get_all_readings()
    await use_case.consume_readings(readings)

if __name__ == "__main__":
    asyncio.run(main())
```

**Performance Improvement:**
- Sequential: 1000 readings × 100ms = 100 seconds
- Concurrent (10 workers): 1000 readings ÷ 10 × 100ms = 10 seconds
- **10x faster** ✅

#### B. Implement Database Adapter

**File:** `adapters/outbound/postgres_repository_adapter.py` (NEW)

```python
"""
PostgreSQL adapter for meter reading persistence

This adapter implements MeterReadingRepositoryPort using PostgreSQL
with basic table structure (suitable for Tier 2).
For Tier 3+, upgrade to TimescaleDB.
"""

import asyncpg
import logging
from typing import Optional, List
from datetime import datetime

from ports.models import MeterReading
from ports.outbound.meter_reading_repository_port import MeterReadingRepositoryPort

logger = logging.getLogger(__name__)


class PostgresRepositoryAdapter(MeterReadingRepositoryPort):
    """Asynchronous PostgreSQL adapter"""

    def __init__(self, connection_string: str, pool_size: int = 10):
        """
        Initialize PostgreSQL connection pool

        Args:
            connection_string: PostgreSQL connection URL
            pool_size: Number of connections in pool
        """
        self.connection_string = connection_string
        self.pool_size = pool_size
        self.pool: Optional[asyncpg.Pool] = None

    async def connect(self):
        """Establish connection pool"""
        self.pool = await asyncpg.create_pool(
            self.connection_string,
            min_size=2,
            max_size=self.pool_size,
        )
        logger.info(f"Connected to PostgreSQL (pool size: {self.pool_size})")

    async def disconnect(self):
        """Close connection pool"""
        if self.pool:
            await self.pool.close()
            logger.info("Disconnected from PostgreSQL")

    async def init_schema(self):
        """Create meter_readings table if not exists"""
        if not self.pool:
            raise RuntimeError("Not connected. Call connect() first.")

        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                CREATE TABLE IF NOT EXISTS meter_readings (
                    id SERIAL PRIMARY KEY,
                    meter_id VARCHAR(50) NOT NULL,
                    i1 FLOAT NOT NULL,
                    i2 FLOAT NOT NULL,
                    i3 FLOAT NOT NULL,
                    timestamp TIMESTAMP NOT NULL,
                    created_at TIMESTAMP DEFAULT NOW(),
                    UNIQUE(meter_id, timestamp)
                );

                CREATE INDEX IF NOT EXISTS idx_meter_timestamp
                ON meter_readings(meter_id, timestamp DESC);
                """
            )
        logger.info("Schema initialized")

    async def save(self, reading: MeterReading) -> None:
        """
        Save meter reading to database

        Args:
            reading: MeterReading to persist

        Raises:
            Exception: If save operation fails
        """
        if not self.pool:
            raise RuntimeError("Not connected. Call connect() first.")

        try:
            async with self.pool.acquire() as conn:
                await conn.execute(
                    """
                    INSERT INTO meter_readings (meter_id, i1, i2, i3, timestamp)
                    VALUES ($1, $2, $3, $4, $5)
                    ON CONFLICT (meter_id, timestamp) DO NOTHING
                    """,
                    reading.meter_id,
                    reading.i1,
                    reading.i2,
                    reading.i3,
                    reading.timestamp,
                )
            logger.debug(f"Saved reading for {reading.meter_id}")

        except Exception as e:
            logger.error(f"Failed to save {reading.meter_id}: {e}")
            raise

    async def get_by_id(self, meter_id: str) -> Optional[MeterReading]:
        """
        Retrieve latest reading for a meter

        Args:
            meter_id: Unique meter identifier

        Returns:
            MeterReading if found, None otherwise
        """
        if not self.pool:
            raise RuntimeError("Not connected. Call connect() first.")

        try:
            async with self.pool.acquire() as conn:
                row = await conn.fetchrow(
                    """
                    SELECT meter_id, i1, i2, i3, timestamp
                    FROM meter_readings
                    WHERE meter_id = $1
                    ORDER BY timestamp DESC
                    LIMIT 1
                    """,
                    meter_id,
                )
                if row:
                    return MeterReading(
                        meter_id=row["meter_id"],
                        i1=row["i1"],
                        i2=row["i2"],
                        i3=row["i3"],
                        timestamp=row["timestamp"],
                    )
                return None

        except Exception as e:
            logger.error(f"Failed to get reading for {meter_id}: {e}")
            raise

    async def get_readings_range(
        self,
        meter_id: str,
        start: datetime,
        end: datetime,
    ) -> List[MeterReading]:
        """
        Get readings for a meter within time range

        Args:
            meter_id: Unique meter identifier
            start: Start timestamp (inclusive)
            end: End timestamp (inclusive)

        Returns:
            List of MeterReading objects
        """
        if not self.pool:
            raise RuntimeError("Not connected. Call connect() first.")

        try:
            async with self.pool.acquire() as conn:
                rows = await conn.fetch(
                    """
                    SELECT meter_id, i1, i2, i3, timestamp
                    FROM meter_readings
                    WHERE meter_id = $1 AND timestamp BETWEEN $2 AND $3
                    ORDER BY timestamp ASC
                    """,
                    meter_id,
                    start,
                    end,
                )
                return [
                    MeterReading(
                        meter_id=row["meter_id"],
                        i1=row["i1"],
                        i2=row["i2"],
                        i3=row["i3"],
                        timestamp=row["timestamp"],
                    )
                    for row in rows
                ]

        except Exception as e:
            logger.error(f"Failed to get range for {meter_id}: {e}")
            raise

    async def get_stats(self) -> dict:
        """Get database statistics"""
        if not self.pool:
            raise RuntimeError("Not connected. Call connect() first.")

        async with self.pool.acquire() as conn:
            count = await conn.fetchval("SELECT COUNT(*) FROM meter_readings")
            distinct = await conn.fetchval(
                "SELECT COUNT(DISTINCT meter_id) FROM meter_readings"
            )
            return {"total_readings": count, "distinct_meters": distinct}
```

**Setup Instructions:**

```bash
# Install PostgreSQL driver
pip install asyncpg

# Create database
createdb meter_readings

# Test connection
psql meter_readings -c "SELECT version();"
```

**Usage in Updated main.py:**

```python
import asyncio
from adapters.outbound.postgres_repository_adapter import PostgresRepositoryAdapter

async def main():
    # Setup database adapter
    db = PostgresRepositoryAdapter("postgresql://user:pass@localhost/meter_readings")
    await db.connect()
    await db.init_schema()

    try:
        # Process readings
        adapter = ArrayMeterReadingAdapter(METER_READINGS_DATA)
        use_case = MeterReadingUseCase(adapter, max_concurrent_tasks=10)
        readings = adapter.get_all_readings()
        await use_case.consume_readings(readings)

        # Verify saved data
        stats = await db.get_stats()
        print(f"Database stats: {stats}")

    finally:
        await db.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
```

#### C. Add Graceful Error Handling

**File:** `application/meter_reading_use_case.py` - Enhanced

Add dead-letter queue support:

```python
class MeterReadingUseCase:
    """Enhanced with error handling"""

    def __init__(
        self,
        input_port,
        repository_port=None,
        notification_port=None,
        max_concurrent_tasks: int = 10,
    ):
        self.input_port = input_port
        self.repository_port = repository_port
        self.notification_port = notification_port
        self.max_concurrent_tasks = max_concurrent_tasks
        self.semaphore = asyncio.Semaphore(max_concurrent_tasks)
        self.failed_readings: List[MeterReading] = []  # Dead-letter queue
        self.processing_stats = {
            "total": 0,
            "succeeded": 0,
            "failed": 0,
            "validation_errors": 0,
        }

    async def _process_single_reading_async(
        self, reading: MeterReading
    ) -> Optional[Exception]:
        """Enhanced with recovery"""
        async with self.semaphore:
            self.processing_stats["total"] += 1

            try:
                # 1. Validate
                self.input_port.process_reading(reading)

                # 2. Calculate
                average_current = (reading.i1 + reading.i2 + reading.i3) / 3

                # 3. Persist (if adapter provided)
                if self.repository_port:
                    try:
                        await self.repository_port.save(reading)
                    except Exception as e:
                        logger.error(f"Persistence failed for {reading.meter_id}: {e}")
                        # Continue even if persistence fails
                        raise

                # 4. Notify (if adapter provided)
                if self.notification_port:
                    try:
                        await self.notification_port.notify_reading_received(reading)
                    except Exception as e:
                        logger.warning(f"Notification failed for {reading.meter_id}: {e}")
                        # Don't fail the whole process for notification errors

                self.processing_stats["succeeded"] += 1
                logger.info(
                    f"✓ {reading.meter_id}: i1={reading.i1}, i2={reading.i2}, "
                    f"i3={reading.i3}, Avg={average_current:.2f}A"
                )
                return None

            except ValueError as e:
                # Validation error - expected
                self.processing_stats["validation_errors"] += 1
                logger.warning(f"✗ Validation error for {reading.meter_id}: {e}")
                self.failed_readings.append(reading)

                # Notify about anomaly
                if self.notification_port:
                    try:
                        await self.notification_port.notify_anomaly(reading, str(e))
                    except Exception:
                        pass  # Non-critical error

                return e

            except Exception as e:
                # Unexpected error
                self.processing_stats["failed"] += 1
                logger.error(f"✗ Processing error for {reading.meter_id}: {e}")
                self.failed_readings.append(reading)
                return e

    async def get_failed_readings(self) -> List[MeterReading]:
        """Return readings that failed processing"""
        return self.failed_readings

    def get_stats(self) -> dict:
        """Return processing statistics"""
        return self.processing_stats
```

---

### Tier 3: Production Scale (1000-10000 Meters)

**Requirements:**
- Streaming data from IoT devices (MQTT/Kafka)
- Time-series optimized database (TimescaleDB)
- Advanced monitoring and alerts
- Distributed processing

#### A. Add Stream Processing Adapter

**File:** `adapters/inbound/kafka_stream_adapter.py` (NEW)

```python
"""
Kafka adapter for real-time meter reading streaming

This adapter allows the system to consume readings from a Kafka topic
in real-time, supporting thousands of concurrent meter devices.
"""

import json
import logging
from typing import AsyncIterator

from aiokafka import AIOKafkaConsumer
from ports.models import MeterReading
from ports.inbound.meter_reading_input_port import MeterReadingInputPort

logger = logging.getLogger(__name__)


class KafkaStreamAdapter(MeterReadingInputPort):
    """Real-time streaming adapter using Kafka"""

    def __init__(
        self,
        bootstrap_servers: str,
        topic: str,
        group_id: str,
        auto_offset_reset: str = "latest",
    ):
        """
        Initialize Kafka consumer

        Args:
            bootstrap_servers: Kafka broker addresses (e.g., "localhost:9092")
            topic: Kafka topic to consume from
            group_id: Consumer group identifier
            auto_offset_reset: Where to start reading ("earliest" or "latest")
        """
        self.bootstrap_servers = bootstrap_servers
        self.topic = topic
        self.group_id = group_id
        self.auto_offset_reset = auto_offset_reset
        self.consumer = None

    async def connect(self):
        """Establish Kafka consumer"""
        self.consumer = AIOKafkaConsumer(
            self.topic,
            bootstrap_servers=self.bootstrap_servers.split(","),
            group_id=self.group_id,
            auto_offset_reset=self.auto_offset_reset,
            value_deserializer=lambda m: json.loads(m.decode("utf-8")),
        )
        await self.consumer.start()
        logger.info(f"Connected to Kafka topic: {self.topic}")

    async def disconnect(self):
        """Close Kafka consumer"""
        if self.consumer:
            await self.consumer.stop()
            logger.info("Disconnected from Kafka")

    async def stream_readings(self) -> AsyncIterator[MeterReading]:
        """
        Stream meter readings from Kafka continuously

        Yields:
            MeterReading objects as they arrive

        Example:
            async for reading in adapter.stream_readings():
                await use_case.process_reading(reading)
        """
        if not self.consumer:
            raise RuntimeError("Not connected. Call connect() first.")

        try:
            async for msg in self.consumer:
                try:
                    reading = MeterReading(**msg.value)
                    yield reading
                except Exception as e:
                    logger.error(f"Failed to parse message: {e}")
                    continue

        except Exception as e:
            logger.error(f"Stream error: {e}")
            raise

    def process_reading(self, reading: MeterReading) -> None:
        """
        Validate meter reading (same as array adapter)

        Args:
            reading: MeterReading to validate

        Raises:
            ValueError: If reading data is invalid
        """
        if not reading.meter_id:
            raise ValueError("Meter ID cannot be empty")

        if not all(isinstance(v, (int, float)) for v in [reading.i1, reading.i2, reading.i3]):
            raise ValueError("Current values (i1, i2, i3) must be numeric")


# Example Docker Compose for local Kafka testing
DOCKER_COMPOSE_KAFKA = """
version: '3'
services:
  zookeeper:
    image: confluentinc/cp-zookeeper:7.0.0
    environment:
      ZOOKEEPER_CLIENT_PORT: 2181

  kafka:
    image: confluentinc/cp-kafka:7.0.0
    depends_on:
      - zookeeper
    ports:
      - "9092:9092"
    environment:
      KAFKA_BROKER_ID: 1
      KAFKA_ZOOKEEPER_CONNECT: zookeeper:2181
      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://kafka:29092,PLAINTEXT_HOST://localhost:9092
      KAFKA_LISTENER_SECURITY_PROTOCOL_MAP: PLAINTEXT:PLAINTEXT,PLAINTEXT_HOST:PLAINTEXT
      KAFKA_INTER_BROKER_LISTENER_NAME: PLAINTEXT
      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 1
"""
```

#### B. Upgrade to TimescaleDB

**File:** `adapters/outbound/timescaledb_repository_adapter.py` (NEW)

```python
"""
TimescaleDB adapter for time-series meter data

TimescaleDB is PostgreSQL optimized for time-series data with:
- Automatic partitioning by time
- Faster queries for time-range operations
- Compression for long-term storage
- Hierarchyarchical data support
"""

import asyncpg
import logging
from typing import Optional, List
from datetime import datetime, timedelta

from ports.models import MeterReading
from ports.outbound.meter_reading_repository_port import MeterReadingRepositoryPort

logger = logging.getLogger(__name__)


class TimescaledbRepositoryAdapter(MeterReadingRepositoryPort):
    """TimescaleDB adapter for time-series meter readings"""

    def __init__(self, connection_string: str, pool_size: int = 20):
        """
        Initialize TimescaleDB connection pool

        Args:
            connection_string: PostgreSQL connection URL
            pool_size: Number of connections in pool (higher for time-series workloads)
        """
        self.connection_string = connection_string
        self.pool_size = pool_size
        self.pool: Optional[asyncpg.Pool] = None

    async def connect(self):
        """Establish connection pool"""
        self.pool = await asyncpg.create_pool(
            self.connection_string,
            min_size=5,
            max_size=self.pool_size,
            command_timeout=60,
        )
        logger.info(f"Connected to TimescaleDB (pool size: {self.pool_size})")

    async def disconnect(self):
        """Close connection pool"""
        if self.pool:
            await self.pool.close()
            logger.info("Disconnected from TimescaleDB")

    async def init_schema(self):
        """Initialize TimescaleDB hypertable for meter readings"""
        if not self.pool:
            raise RuntimeError("Not connected. Call connect() first.")

        async with self.pool.acquire() as conn:
            # Create extension
            await conn.execute("CREATE EXTENSION IF NOT EXISTS timescaledb")

            # Create regular table
            await conn.execute(
                """
                CREATE TABLE IF NOT EXISTS meter_readings (
                    time TIMESTAMP NOT NULL,
                    meter_id VARCHAR(50) NOT NULL,
                    i1 FLOAT NOT NULL,
                    i2 FLOAT NOT NULL,
                    i3 FLOAT NOT NULL
                );
                """
            )

            # Convert to hypertable (auto-partitioned by time)
            try:
                await conn.execute(
                    """
                    SELECT create_hypertable(
                        'meter_readings',
                        'time',
                        if_not_exists => TRUE,
                        chunk_time_interval => INTERVAL '1 day'
                    );
                    """
                )
            except asyncpg.PostgresError as e:
                if "already a hypertable" not in str(e):
                    raise

            # Create indexes
            await conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_meter_readings_meter_id
                ON meter_readings (meter_id, time DESC);
                """
            )

        logger.info("TimescaleDB schema initialized with hypertable")

    async def save(self, reading: MeterReading) -> None:
        """Save reading (optimized for bulk writes)"""
        if not self.pool:
            raise RuntimeError("Not connected. Call connect() first.")

        try:
            async with self.pool.acquire() as conn:
                await conn.execute(
                    """
                    INSERT INTO meter_readings (time, meter_id, i1, i2, i3)
                    VALUES ($1, $2, $3, $4, $5)
                    ON CONFLICT DO NOTHING
                    """,
                    reading.timestamp,
                    reading.meter_id,
                    reading.i1,
                    reading.i2,
                    reading.i3,
                )
        except Exception as e:
            logger.error(f"Failed to save {reading.meter_id}: {e}")
            raise

    async def get_by_id(self, meter_id: str) -> Optional[MeterReading]:
        """Get latest reading for meter"""
        if not self.pool:
            raise RuntimeError("Not connected. Call connect() first.")

        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT time, meter_id, i1, i2, i3
                FROM meter_readings
                WHERE meter_id = $1
                ORDER BY time DESC
                LIMIT 1
                """,
                meter_id,
            )
            if row:
                return MeterReading(
                    meter_id=row["meter_id"],
                    i1=row["i1"],
                    i2=row["i2"],
                    i3=row["i3"],
                    timestamp=row["time"],
                )
            return None

    async def get_hourly_average(
        self,
        meter_id: str,
        start: datetime,
        end: datetime,
    ) -> List[dict]:
        """Get hourly average currents (time-series aggregation)"""
        if not self.pool:
            raise RuntimeError("Not connected. Call connect() first.")

        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT
                    time_bucket('1 hour', time) AS hour,
                    meter_id,
                    AVG(i1) AS avg_i1,
                    AVG(i2) AS avg_i2,
                    AVG(i3) AS avg_i3,
                    COUNT(*) AS readings_count
                FROM meter_readings
                WHERE meter_id = $1 AND time BETWEEN $2 AND $3
                GROUP BY hour, meter_id
                ORDER BY hour DESC
                """,
                meter_id,
                start,
                end,
            )
            return [dict(row) for row in rows]

    async def detect_anomalies(
        self,
        meter_id: str,
        window_hours: int = 24,
        std_dev_threshold: float = 3.0,
    ) -> List[dict]:
        """Detect anomalies using moving average (Tier 3 feature)"""
        if not self.pool:
            raise RuntimeError("Not connected. Call connect() first.")

        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                WITH stats AS (
                    SELECT
                        time,
                        i1,
                        AVG(i1) OVER (ORDER BY time ROWS BETWEEN $2 PRECEDING AND CURRENT ROW) AS moving_avg,
                        STDDEV(i1) OVER (ORDER BY time ROWS BETWEEN $2 PRECEDING AND CURRENT ROW) AS moving_stddev
                    FROM meter_readings
                    WHERE meter_id = $1 AND time > NOW() - INTERVAL '1 day'
                )
                SELECT
                    time,
                    i1,
                    moving_avg,
                    moving_stddev,
                    ABS(i1 - moving_avg) / NULLIF(moving_stddev, 0) AS z_score
                FROM stats
                WHERE ABS(i1 - moving_avg) / NULLIF(moving_stddev, 0) > $3
                ORDER BY time DESC
                """,
                meter_id,
                window_hours,
                std_dev_threshold,
            )
            return [dict(row) for row in rows]
```

---

## Part 3: Monitoring and Observability

### Add Structured Logging

**File:** `config/logging_config.py` (NEW)

```python
"""Logging configuration for production"""

import logging
import json
from datetime import datetime


class JsonFormatter(logging.Formatter):
    """Format logs as JSON for easy parsing"""

    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data)


def setup_logging(level=logging.INFO):
    """Configure logging for production"""
    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    # Console handler with JSON formatting
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root_logger.addHandler(handler)

    # Reduce noise from third-party loggers
    logging.getLogger("asyncpg").setLevel(logging.WARNING)
    logging.getLogger("aiokafka").setLevel(logging.WARNING)

    return root_logger
```

### Add Metrics Collection

**File:** `application/metrics.py` (NEW)

```python
"""Metrics collection for monitoring"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict
import time


@dataclass
class ProcessingMetrics:
    """Tracks processing metrics"""

    start_time: datetime = field(default_factory=datetime.now)
    total_readings: int = 0
    successful_readings: int = 0
    failed_readings: int = 0
    validation_errors: int = 0
    persistence_errors: int = 0
    notification_errors: int = 0
    processing_times_ms: list = field(default_factory=list)

    @property
    def success_rate(self) -> float:
        """Success rate as percentage"""
        if self.total_readings == 0:
            return 0.0
        return (self.successful_readings / self.total_readings) * 100

    @property
    def avg_processing_time_ms(self) -> float:
        """Average processing time in milliseconds"""
        if not self.processing_times_ms:
            return 0.0
        return sum(self.processing_times_ms) / len(self.processing_times_ms)

    @property
    def p95_processing_time_ms(self) -> float:
        """95th percentile processing time"""
        if not self.processing_times_ms:
            return 0.0
        sorted_times = sorted(self.processing_times_ms)
        index = int(len(sorted_times) * 0.95)
        return sorted_times[index]

    @property
    def elapsed_seconds(self) -> float:
        """Elapsed time since start"""
        return (datetime.now() - self.start_time).total_seconds()

    @property
    def throughput_per_second(self) -> float:
        """Readings processed per second"""
        if self.elapsed_seconds == 0:
            return 0.0
        return self.successful_readings / self.elapsed_seconds

    def to_dict(self) -> Dict:
        """Convert metrics to dictionary for logging"""
        return {
            "total_readings": self.total_readings,
            "successful_readings": self.successful_readings,
            "failed_readings": self.failed_readings,
            "success_rate_percent": round(self.success_rate, 2),
            "avg_processing_time_ms": round(self.avg_processing_time_ms, 2),
            "p95_processing_time_ms": round(self.p95_processing_time_ms, 2),
            "elapsed_seconds": round(self.elapsed_seconds, 2),
            "throughput_readings_per_sec": round(self.throughput_per_second, 2),
            "validation_errors": self.validation_errors,
            "persistence_errors": self.persistence_errors,
            "notification_errors": self.notification_errors,
        }
```

---

## Part 4: Implementation Checklist

### Phase 1: Tier 2 (Immediate - 1-2 weeks)

- [ ] Add async/await to `MeterReadingUseCase`
- [ ] Implement `PostgresRepositoryAdapter`
- [ ] Add error handling with dead-letter queue
- [ ] Add structured logging with JSON formatter
- [ ] Add metrics collection
- [ ] Write unit tests for async code
- [ ] Load test with 1000 readings
- [ ] Document database schema and queries

### Phase 2: Tier 3 (Medium-term - 2-4 weeks)

- [ ] Migrate from PostgreSQL to TimescaleDB
- [ ] Implement `KafkaStreamAdapter` for streaming data
- [ ] Add time-series specific queries (hourly averages)
- [ ] Implement anomaly detection logic
- [ ] Add circuit breaker for external calls
- [ ] Setup Prometheus metrics export
- [ ] Configure alerting rules
- [ ] Document streaming architecture

### Phase 3: Tier 4 (Long-term - 4+ weeks)

- [ ] Implement horizontal scaling (multiple workers)
- [ ] Add distributed tracing (Jaeger)
- [ ] Setup containerization (Docker)
- [ ] Add Kubernetes orchestration
- [ ] Implement backpressure handling
- [ ] Add data compression for long-term storage
- [ ] Setup disaster recovery procedures

---

## Part 5: Testing at Scale

### Load Testing Script

**File:** `tests/load_test.py` (NEW)

```python
"""Load testing script to verify scalability"""

import asyncio
import time
import random
from datetime import datetime
from typing import List

from ports.models import MeterReading
from application.meter_reading_use_case import MeterReadingUseCase
from adapters.inbound.array_meter_reading_adapter import ArrayMeterReadingAdapter


async def load_test(num_readings: int = 1000, concurrent_workers: int = 10):
    """
    Load test the system with specified number of readings

    Args:
        num_readings: Number of readings to process
        concurrent_workers: Number of concurrent tasks
    """
    print(f"\n{'='*80}")
    print(f"LOAD TEST: {num_readings} readings with {concurrent_workers} workers")
    print(f"{'='*80}\n")

    # Generate synthetic readings
    readings = [
        MeterReading(
            meter_id=f"METER-{i % 100:03d}",  # 100 unique meters
            i1=random.uniform(3.0, 6.0),
            i2=random.uniform(3.0, 6.0),
            i3=random.uniform(3.0, 6.0),
            timestamp=datetime.now(),
        )
        for i in range(num_readings)
    ]

    # Create adapter and use case
    adapter = ArrayMeterReadingAdapter([])  # Empty data
    use_case = MeterReadingUseCase(adapter, max_concurrent_tasks=concurrent_workers)

    # Run load test
    start_time = time.time()
    await use_case.consume_readings(readings)
    elapsed = time.time() - start_time

    # Print results
    stats = use_case.get_stats()
    print(f"\nResults:")
    print(f"  Total Readings: {stats['total']}")
    print(f"  Successful: {stats['succeeded']}")
    print(f"  Failed: {stats['failed']}")
    print(f"  Success Rate: {(stats['succeeded']/stats['total']*100):.1f}%")
    print(f"  Total Time: {elapsed:.2f}s")
    print(f"  Throughput: {stats['succeeded']/elapsed:.0f} readings/sec")
    print(f"  Avg Latency: {(elapsed/stats['succeeded']*1000):.2f}ms per reading")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    # Test at different scales
    test_configs = [
        (100, 5),      # 100 readings, 5 workers
        (1000, 10),    # 1000 readings, 10 workers
        (5000, 20),    # 5000 readings, 20 workers
        (10000, 50),   # 10000 readings, 50 workers
    ]

    for num_readings, workers in test_configs:
        asyncio.run(load_test(num_readings, workers))
```

---

## Part 6: Performance Targets by Tier

| Metric | Tier 2 (1K meters) | Tier 3 (10K meters) | Tier 4 (100K meters) |
|--------|-------------------|-------------------|---------------------|
| **Max Throughput** | 100 readings/sec | 1000 readings/sec | 10000 readings/sec |
| **Avg Latency** | <100ms | <50ms | <20ms |
| **P95 Latency** | <500ms | <200ms | <100ms |
| **Storage** | <5GB/day | <50GB/day | <500GB/day |
| **Memory per instance** | <1GB | <2GB | <4GB |
| **CPU per instance** | 2 cores | 4 cores | 8 cores |
| **Concurrent connections** | 20 | 100 | 500 |
| **Error recovery** | Per-reading | Per-reading + Retry | Auto-retry + Circuit-breaker |

---

## Conclusion

Your hexagonal architecture provides an **excellent foundation** for scaling to 1000+ meters. The key to successful scaling is implementing adapters in phases:

1. **Tier 2:** Add async + database persistence (handles 1000s)
2. **Tier 3:** Add streaming + time-series DB (handles 10000s)
3. **Tier 4:** Add distribution + advanced monitoring (handles 100000s)

Each upgrade stays **within the architecture pattern** - new requirements = new adapters, no changes to core logic.

---

**Document Status:** Complete
**Last Reviewed:** 2025-10-28
**Next Review:** After Tier 2 implementation
