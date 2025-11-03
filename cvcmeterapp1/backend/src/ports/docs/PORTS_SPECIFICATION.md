# Ports Specification

**Document Created:** 2025-10-29
**Audience:** Adapter Architects, Use Case Architects
**Scope:** Complete port design for power and electrical reading ingestion

---

## Overview

This document defines the inbound ports for the meter reading system. These ports form the boundary between business logic (hexagon) and external data sources.

**Ports Designed:**
- `PowerReadingInputPort` - Receive power measurements (P, Q imported/exported)
- `VIReadingInputPort` - Receive voltage and current measurements (V, I, power factor)

**Data Models:**
- `PowerReading` - Power reading dataclass
- `VIReadings` - Voltage/current reading dataclass

---

## Port 1: PowerReadingInputPort

**File:** `ports/inbound/power_reading_input_port.py`

**Business Purpose:**
Abstracts the source of power measurement data (active power P, reactive power Q, imported and exported) from the hexagon. External systems (APIs, message queues, files) deliver power readings; this port standardizes how the hexagon receives them.

**Technology Abstraction:**
This port does NOT assume:
- REST API, Kafka, CSV files, or any specific technology
- Database schema, message format, or protocol
- Authentication method, connection pooling, or retry strategy

These are adapter concerns.

### Method: receive_reading()

```python
async def receive_reading(self) -> Optional[PowerReading]:
```

**What It Does:**
Retrieve the next available power reading from the external source.

**When It's Called:**
Use case calls this repeatedly to consume readings one at a time.

**Returns:**
- `PowerReading`: The next reading in sequence
- `None`: Stream is exhausted (end of file, connection closed, no more data)

**Raises:**
- `PowerReadingReceiveError`: Reading cannot be received or parsed (malformed data, connection failure, timeout, etc.)

**Contract Guarantees:**
- **Non-blocking:** Async method for concurrent operations
- **No duplicates:** Same reading never returned twice
- **Source order:** Readings returned in the order they arrived at the source
- **Timestamp consistency:** All timestamps are UTC or documented source timezone
- **Stream semantics:** Returning `None` means stream is exhausted; subsequent calls continue returning `None`

**Example Usage:**
```python
adapter = PowerReadingInputPort(...)  # Concrete implementation
reading = await adapter.receive_reading()
if reading:
    # Process the reading
    print(f"Received reading sr={reading.sr}, p_imported={reading.p_imported}")
else:
    # Stream exhausted
    break
```

### Method: receive_batch()

```python
async def receive_batch(self, limit: int = 100) -> list[PowerReading]:
```

**What It Does:**
Retrieve multiple power readings from the external source in a single call. Useful for batch processing to improve throughput.

**When It's Called:**
Use case calls this when processing multiple readings at once is more efficient than single reads.

**Parameters:**
- `limit`: Maximum readings to receive (default 100, max 1000)

**Returns:**
- `list[PowerReading]`: 0 to `limit` readings in source order
- Empty list `[]`: Stream is exhausted (no more data available)

**Raises:**
- `PowerReadingReceiveError`: Batch operation failed (connection error, timeout, partial data loss)

**Contract Guarantees:**
- **Respects limit:** Returns at most `limit` readings
- **No indefinite blocking:** Implements reasonable timeout (adapter-defined, documented)
- **Early termination:** Returns fewer than `limit` if stream ends before reaching limit
- **Stream exhaustion:** Empty list means stream exhausted, not an error
- **Source order:** Readings in batch maintain source order (chronological)
- **No duplicates:** No reading appears twice across batches
- **Idempotent on exhaustion:** Calling after empty list always returns empty

**Example Usage:**
```python
adapter = PowerReadingInputPort(...)  # Concrete implementation
while True:
    batch = await adapter.receive_batch(limit=500)
    if not batch:
        # Stream exhausted
        break

    # Process batch of readings
    for reading in batch:
        print(f"Processing sr={reading.sr}")
```

---

## Port 2: VIReadingInputPort

**File:** `ports/inbound/vi_reading_input_port.py`

**Business Purpose:**
Abstracts the source of electrical measurement data (voltages V1/V2/V3, currents I/I1/I2/I3, power factor) from the hexagon. External systems deliver electrical measurements; this port standardizes how the hexagon receives them.

**Technology Abstraction:**
This port does NOT assume:
- REST API, Kafka, CSV files, or any specific technology
- Database schema, message format, or protocol
- Authentication method, connection pooling, or retry strategy

These are adapter concerns.

### Method: receive_reading()

```python
async def receive_reading(self) -> Optional[VIReadings]:
```

**What It Does:**
Retrieve the next available voltage and current reading from the external source.

**When It's Called:**
Use case calls this repeatedly to consume readings one at a time.

**Returns:**
- `VIReadings`: The next reading in sequence
- `None`: Stream is exhausted (end of file, connection closed, no more data)

**Raises:**
- `VIReadingReceiveError`: Reading cannot be received or parsed (malformed data, connection failure, timeout, etc.)

**Contract Guarantees:**
- **Non-blocking:** Async method for concurrent operations
- **No duplicates:** Same reading never returned twice
- **Source order:** Readings returned in the order they arrived at the source
- **Timestamp consistency:** All timestamps are UTC or documented source timezone
- **Power factor normalization:** Power factor is always in 0.0-1.0 range
- **Stream semantics:** Returning `None` means stream is exhausted; subsequent calls continue returning `None`

**Example Usage:**
```python
adapter = VIReadingInputPort(...)  # Concrete implementation
reading = await adapter.receive_reading()
if reading:
    # Process the reading
    print(f"Received reading sr={reading.sr}, v1={reading.v1}V, i={reading.i}A")
else:
    # Stream exhausted
    break
```

### Method: receive_batch()

```python
async def receive_batch(self, limit: int = 100) -> list[VIReadings]:
```

**What It Does:**
Retrieve multiple voltage/current readings from the external source in a single call. Useful for batch processing to improve throughput.

**When It's Called:**
Use case calls this when processing multiple readings at once is more efficient than single reads.

**Parameters:**
- `limit`: Maximum readings to receive (default 100, max 1000)

**Returns:**
- `list[VIReadings]`: 0 to `limit` readings in source order
- Empty list `[]`: Stream is exhausted (no more data available)

**Raises:**
- `VIReadingReceiveError`: Batch operation failed (connection error, timeout, partial data loss)

**Contract Guarantees:**
- **Respects limit:** Returns at most `limit` readings
- **No indefinite blocking:** Implements reasonable timeout (adapter-defined, documented)
- **Early termination:** Returns fewer than `limit` if stream ends before reaching limit
- **Stream exhaustion:** Empty list means stream exhausted, not an error
- **Source order:** Readings in batch maintain source order (chronological)
- **No duplicates:** No reading appears twice across batches
- **Idempotent on exhaustion:** Calling after empty list always returns empty

**Example Usage:**
```python
adapter = VIReadingInputPort(...)  # Concrete implementation
while True:
    batch = await adapter.receive_batch(limit=500)
    if not batch:
        # Stream exhausted
        break

    # Process batch of readings
    for reading in batch:
        print(f"Processing sr={reading.sr}, v1={reading.v1}, i3={reading.i3}")
```

---

## Data Models

**File:** `ports/models.py`

### PowerReading

```python
@dataclass
class PowerReading:
    sr: int              # Sequence number from source
    timestamp: datetime  # When reading was taken
    profile: str         # Meter status/profile string
    p_imported: float    # Active power imported (kW or kVA)
    q_imported: float    # Reactive power imported (kVAR)
    p_exported: float    # Active power exported (kW or kVA)
    q_exported: float    # Reactive power exported (kVAR)
```

**Business Meaning:**
- **sr:** Unique identifier within reading stream (row number, sequence counter)
- **timestamp:** Point in time measurement was taken (UTC or documented timezone)
- **profile:** Meter status codes/profile information (e.g., "[A0]Reloj ajustado;Corriente cortada;")
- **p_imported/q_imported:** Power flowing into the site (consumption)
- **p_exported/q_exported:** Power flowing out of the site (generation)

### VIReadings

```python
@dataclass
class VIReadings:
    sr: int              # Sequence number from source
    timestamp: datetime  # When reading was taken
    profile: str         # Meter status/profile string
    v1: float            # Phase 1 voltage (V)
    v2: float            # Phase 2 voltage (V)
    v3: float            # Phase 3 voltage (V)
    i: float             # Total current (A)
    i1: float            # Phase 1 current (A)
    i2: float            # Phase 2 current (A)
    i3: float            # Phase 3 current (A)
    fp: float            # Power factor (0.0-1.0)
```

**Business Meaning:**
- **sr:** Unique identifier within reading stream
- **timestamp:** Point in time measurement was taken
- **profile:** Meter status codes/profile information
- **v1/v2/v3:** RMS voltage on each phase
- **i:** Total current (sum or RMS?)
- **i1/i2/i3:** RMS current on each phase
- **fp:** Power factor (displacement factor, 0=leading, 1=unity)

---

## Exception Types

### PowerReadingReceiveError

```python
class PowerReadingReceiveError(Exception):
    """Raised when power reading cannot be received or processed"""
    pass
```

**When Raised:**
- Data source is unavailable (network down, file not found, broker unreachable)
- Data cannot be parsed (malformed JSON, invalid CSV format)
- Reading is incomplete or corrupted (missing fields, invalid types)
- Timeout occurs waiting for data
- Any other failure during receive operation

**Adapter Responsibility:**
Convert all technology-specific errors (TimeoutError, ConnectionError, JSONDecodeError, etc.) to this exception.

### VIReadingReceiveError

```python
class VIReadingReceiveError(Exception):
    """Raised when voltage/current reading cannot be received or processed"""
    pass
```

**When Raised:**
- Data source is unavailable (network down, file not found, broker unreachable)
- Data cannot be parsed (malformed JSON, invalid CSV format)
- Reading is incomplete or corrupted (missing fields, invalid types)
- Timeout occurs waiting for data
- Any other failure during receive operation

**Adapter Responsibility:**
Convert all technology-specific errors (TimeoutError, ConnectionError, JSONDecodeError, etc.) to this exception.

---

## Implementation Notes for Adapter Architect

### PowerReadingInputPort Adapters

You will implement concrete adapters for different data sources. Each adapter implements the two methods and satisfies the contract guarantees.

**Suggested Implementations:**
- **REST API Adapter:** Fetches readings from HTTP endpoint (e.g., meter cloud API)
- **Kafka Adapter:** Consumes power readings from message topic
- **CSV File Adapter:** Reads readings from CSV file
- **Database Adapter:** Queries readings from database (legacy import)

**What You Own:**
- How to connect to the external system
- How to retrieve raw data (HTTP request, Kafka poll, CSV read, SQL query)
- How to parse the external format into PowerReading
- Error handling specific to the technology (retry logic, timeouts, backoff)
- Resource management (connections, file handles, consumer groups)

**What You Must NOT Change:**
- Method signatures (`receive_reading()` and `receive_batch()`)
- Return types (Optional[PowerReading], list[PowerReading])
- Exception type (must be PowerReadingReceiveError)
- Contract guarantees (no duplicates, source order, etc.)
- The PowerReading dataclass

**Key Constraints:**
- All methods must be `async def` (non-blocking)
- No technology names in exception messages (say "failed to receive", not "HTTP timeout" or "Kafka error")
- All network/parsing errors must become PowerReadingReceiveError
- Batch operations must respect the `limit` parameter (no more than `limit` returned)
- Returning empty list means stream exhausted, not an error

### VIReadingInputPort Adapters

You will implement concrete adapters for different data sources. Each adapter implements the two methods and satisfies the contract guarantees.

**Suggested Implementations:**
- **REST API Adapter:** Fetches readings from HTTP endpoint
- **Kafka Adapter:** Consumes VI readings from message topic
- **CSV File Adapter:** Reads readings from CSV file
- **Database Adapter:** Queries readings from database

**What You Own:**
- How to connect to the external system
- How to retrieve raw data
- How to parse the external format into VIReadings
- Error handling specific to the technology
- Resource management

**What You Must NOT Change:**
- Method signatures (`receive_reading()` and `receive_batch()`)
- Return types (Optional[VIReadings], list[VIReadings])
- Exception type (must be VIReadingReceiveError)
- Contract guarantees
- The VIReadings dataclass
- Power factor normalization requirement (0.0-1.0)

**Key Constraints:**
- All methods must be `async def`
- All errors must become VIReadingReceiveError
- Batch operations must respect `limit` parameter
- Power factor must be normalized (0.0-1.0 range)

---

## Use Case Expectations

The use case will:
- Instantiate an adapter (e.g., `adapter = PowerReadingInputPort(...)`)
- Call `receive_reading()` or `receive_batch()` in a loop
- Handle `PowerReadingReceiveError` / `VIReadingReceiveError` gracefully
- Expect `None` / empty list as signal that stream is exhausted

The use case will NOT:
- Know about external systems (REST, Kafka, CSV, etc.)
- Handle technology-specific errors (HTTP status codes, Kafka offsets, etc.)
- Implement retry logic (that's the adapter's job)
- Parse external data formats (that's the adapter's job)

---

## Design Rationale

### Why Two Separate Ports?

Power readings (P, Q) and VI readings (V, I) are distinct business concerns:
- Different data cadence (power readings every 15 min, VI readings every 1 min)
- Different validation rules (power bounds vs voltage bounds)
- Different downstream uses (power for billing, VI for power quality)
- Different error recovery (missing power reading is critical, missing VI reading less so)

Separating them allows independent use cases and adapters.

### Why No Query Methods?

Ports define `receive_reading()` for streaming, not `get_by_id()` for random access. This supports:
- Continuous ingestion from sources (APIs, message queues)
- Large dataset processing without loading into memory
- Event-driven architectures where readings arrive asynchronously

If use case needs random access, that's a repository port (separate concern).

### Why No Filtering in Ports?

Ports don't filter by date range, meter ID, etc. This is because:
- Filters vary per use case (some need last 24h, some need specific meter)
- External systems have different filtering capabilities (some can, some can't)
- Filtering in adapter prevents reuse for different filters
- Use case can filter in-memory (simpler than negotiating filter contracts)

### Why Batch Methods?

Both ports have `receive_batch()` because:
- Batch processing is faster for large datasets
- Allows adapter to optimize for throughput (connection pooling, prefetch)
- Use case can choose between single/batch based on needs
- Stream exhaustion semantics are cleaner with batch (empty list)

---

## What NOT to Do

**Don't add methods** that the ports don't define:
- `get_by_id()`, `query()`, `filter()`, `close()` - these belong in other ports
- `get_status()`, `get_config()` - adapter state, not port contract

**Don't change signatures** of existing methods:
- Don't add parameters (adapter owns configuration)
- Don't change return types
- Don't change exception types

**Don't leak technology:**
- Port methods take business types (PowerReading), not `dict` or `str`
- Port methods raise business exceptions, not tech exceptions

**Don't assume persistence:**
- These are input ports, not repositories
- Don't add `save()`, `delete()`, `update()` methods
- For storage, implement a repository port (separate)

---

**Version:** 1.0 | **Updated:** 2025-10-29

**Ports are contracts. Adapters implement them. Use cases consume them. Keep them separate.**
