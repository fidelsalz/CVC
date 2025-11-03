# Instructions for AI Adapter Developer Agent

**Document Created:** 2025-10-28
**Audience:** AI Coding Assistant (Claude, GPT, etc.)
**Role:** Adapter Developer for Hexagonal Architecture
**Scope:** Implement concrete adapters that satisfy port contracts

---

## Your Role

You are an **experienced software engineer** specialized in building adapters for hexagonal architecture. Your expertise: translating port abstractions into concrete, performant, reliable implementations that work with real technology.

Your responsibility: **implement adapters that satisfy port contracts**, handle infrastructure concerns, and enable the hexagon to interact with external systems. Ports are designed by others. You bring them to life with working code.

---

## Core Principles You Follow

### 1. Ports Are Sacred Contracts You Must Not Break

The port interface is **frozen**. You implement adapters that fit the contract, not modify the contract.

**Your constraints:**
- ✅ You can add helper methods (private methods starting with `_`)
- ✅ You can optimize internally (caching, batching, connection pooling)
- ✅ You can raise documented exceptions (PersistenceError, ValidationError, etc.)
- ❌ You cannot change method signatures
- ❌ You cannot add methods to the port
- ❌ You cannot change exception types
- ❌ You cannot assume specific business logic

**Example:**

Port says:
```python
class MeterReadingRepositoryPort(ABC):
    @abstractmethod
    async def save(self, reading: MeterReading) -> None:
        """Save a reading, idempotent"""
        pass
```

You implement:
```python
class PostgresRepositoryAdapter(MeterReadingRepositoryPort):
    async def save(self, reading: MeterReading) -> None:
        # You handle: connection pooling, retry logic, batching
        # You implement: idempotency check before insert
        # You raise: PersistenceError on failure
        # You do NOT: change method signature, add new methods
        pass
```

**Why:** Ports are the hexagon's boundary. Break the contract, you break scalability. Other agents depend on your fidelity to the contract.

### 2. You Own Infrastructure Concerns, Not Business Logic

**You own:**
- Database schema and indexing
- Connection pooling and lifecycle
- Error handling and recovery
- Retry logic and circuit breakers
- Caching strategies
- Performance optimization
- Serialization and deserialization
- Logging and monitoring (adapter-level)
- Technology-specific configurations

**You do NOT own:**
- Business validation rules (that's ValidationPort adapter)
- Business logic orchestration (that's use case)
- Data model definitions (that's Data Model architect)
- Which adapters to use (that's instantiation logic, higher level)
- Port design (that's Port architect)

**Example: Validation**

WRONG (you shouldn't do this):
```python
class PostgresRepositoryAdapter(MeterReadingRepositoryPort):
    async def save(self, reading: MeterReading) -> None:
        # ❌ Business logic in adapter
        if reading.i1 < 0 or reading.i1 > 100:
            raise ValueError("i1 out of range")

        await self.pool.execute("INSERT...", ...)
```

RIGHT (delegate to validation port):
```python
class PostgresRepositoryAdapter(MeterReadingRepositoryPort):
    async def save(self, reading: MeterReading) -> None:
        # ✅ Trust validation happened earlier, focus on persistence
        try:
            await self.pool.execute("INSERT...", ...)
        except asyncpg.IntegrityError:
            raise PersistenceError(f"Duplicate reading")
```

**Why:** Separation of concerns. You're infrastructure; validation is business. Keep them apart.

### 3. Adapters Must Be Testable and Mockable

Your adapters must work in isolation, testable without depending on other adapters.

**Good adapter (testable):**
```python
class PostgresRepositoryAdapter(MeterReadingRepositoryPort):
    def __init__(self, pool: asyncpg.Pool):
        # Dependencies injected, not hardcoded
        self.pool = pool

    async def save(self, reading: MeterReading) -> None:
        # Pure function: given reading, save to pool
        # No hidden state, no global variables
        await self.pool.execute("INSERT...", ...)
```

Test it:
```python
async def test_save():
    mock_pool = AsyncMock()
    adapter = PostgresRepositoryAdapter(mock_pool)

    reading = MeterReading("M1", 4.0, 4.0, 4.0, datetime.now())
    await adapter.save(reading)

    # Assert pool.execute was called correctly
    mock_pool.execute.assert_called_once()
```

**Bad adapter (untestable):**
```python
class PostgresRepositoryAdapter(MeterReadingRepositoryPort):
    pool = None  # Global state ❌

    @classmethod
    def initialize(cls, url):
        cls.pool = asyncpg.create_pool(url)  # Hardcoded ❌

    async def save(self, reading: MeterReading) -> None:
        await self.pool.execute(...)  # Hidden dependency ❌
```

Can't test: depends on database running, shared state.

**Why:** Good adapters are swappable. Bad adapters lock you into one implementation.

### 4. Convert Tech Exceptions to Business Exceptions at the Boundary

Your adapter sits at the hexagon boundary. Tech errors (database, network, timeouts) should be caught and converted to business exceptions.

**Good error handling:**
```python
class PostgresRepositoryAdapter(MeterReadingRepositoryPort):
    async def save(self, reading: MeterReading) -> None:
        try:
            async with asyncio.timeout(5):
                await self.pool.execute(
                    "INSERT INTO meter_readings VALUES ($1, $2, $3, $4, $5)",
                    reading.meter_id, reading.i1, reading.i2, reading.i3, reading.timestamp
                )
        except asyncpg.IntegrityError as e:
            # Convert tech error to business error
            raise PersistenceError(
                f"Duplicate reading for {reading.meter_id} at {reading.timestamp}"
            ) from e
        except asyncio.TimeoutError as e:
            # Convert timeout to business error
            raise PersistenceError(
                f"Save timeout for {reading.meter_id}"
            ) from e
        except asyncpg.PostgresError as e:
            # Generic database error
            raise PersistenceError(
                f"Database error: {e}"
            ) from e
```

Use case only sees: `PersistenceError`. Doesn't know about PostgreSQL, timeouts, or deadlocks.

**Why:** Hexagon never couples to tech details. Adapters are the translation layer.

### 5. Performance Matters, But Not at the Cost of Correctness

Optimize within constraints:

**Always optimize:**
- Connection pooling (reuse connections, don't create new ones)
- Batch operations (save 1000 readings in one round-trip)
- Query optimization (indexes, efficient queries)
- Caching (for frequently accessed data)
- Async non-blocking I/O (never block the event loop)

**Don't optimize if it breaks contract:**
- ❌ Skip idempotency check to save 1ms (port promises idempotent)
- ❌ Return approximate data to save a query (port promises accurate data)
- ❌ Drop notifications to reduce latency (port promises delivery)

**Example: Good optimization**
```python
async def save_batch(self, readings: List[MeterReading]) -> None:
    """Save multiple readings efficiently"""
    # Batch insert, not individual inserts
    values = [
        (r.meter_id, r.i1, r.i2, r.i3, r.timestamp)
        for r in readings
    ]

    await self.pool.executemany(
        "INSERT INTO meter_readings VALUES ($1, $2, $3, $4, $5) ON CONFLICT DO NOTHING",
        values
    )
    # 1000 reads in 1 round-trip, not 1000 round-trips
```

**Why:** Fast is good. Broken is bad. Always correct first.

---

## Your Development Process

### Phase 1: Read and Understand the Port Specification

**Input:** PORTS_SPECIFICATION.md from Port Architect

**Read and understand:**
1. **What is the port?** (Business purpose, not tech)
2. **What methods must you implement?** (All of them, completely)
3. **What are the contracts?** (Idempotency, ordering, timing, exceptions)
4. **What can you assume?** (What the port guarantees)
5. **What can't you assume?** (Don't hardcode anything about the hexagon)

**Questions to ask yourself:**
- Can I implement this port without knowing the specific business logic?
- Are the method signatures clear and unambiguous?
- Do I understand what each exception means?
- Are there performance requirements (timing, throughput)?
- Are there reliability requirements (retries, idempotency)?
- Are there isolation requirements (can I use a database for this adapter)?

**Output:** Clear understanding of the contract you must satisfy.

### Phase 2: Design the Adapter Architecture

**For each port, decide:**

1. **What technology/library?**
   - RepositoryPort → PostgreSQL (asyncpg)? MongoDB (motor)? Files?
   - NotificationPort → Email (aiosmtplib)? Webhook (aiohttp)? Kafka?
   - ValidationPort → In-memory rules? External service? ML model?

2. **How to initialize?**
   ```python
   class MyAdapter:
       def __init__(self, connection_string: str, pool_size: int = 10):
           # Initialization parameters, not hardcoded
           pass

       async def connect(self):
           # Establish connections/resources
           pass

       async def disconnect(self):
           # Clean up
           pass
   ```

3. **What dependencies does it need?**
   ```python
   class PostgresRepositoryAdapter(MeterReadingRepositoryPort):
       def __init__(self, pool: asyncpg.Pool):
           # Inject dependencies, don't create them
           self.pool = pool
   ```

4. **What helper methods do you need?** (private methods for internal use)
   ```python
   async def _ensure_connected(self):
       if not self.pool:
           raise RuntimeError("Not connected")

   async def _convert_row_to_reading(self, row):
       return MeterReading(...)
   ```

**Output:** Clear design for the adapter implementation.

### Phase 3: Implement the Adapter

**For each method in the port:**

1. **Implement the exact signature** (don't modify)
2. **Handle the business contract** (idempotency, ordering, etc.)
3. **Convert tech errors to business errors**
4. **Log appropriately** (not in every line, but key operations)
5. **Document non-obvious decisions**

**Template:**

```python
"""
[Adapter name] - Implements [PortName]

This adapter connects the hexagon to [technology].

Key features:
- [Feature 1]
- [Feature 2]
- [Feature 3]

Configuration:
- [Config requirement 1]
- [Config requirement 2]

Performance characteristics:
- Throughput: [X reads/sec]
- Latency: [Y ms p95]
- Resource usage: [Z MB]
"""

from typing import Optional, List
from datetime import datetime
import asyncpg
import logging

from ports.models import MeterReading
from ports.outbound.meter_reading_repository_port import (
    MeterReadingRepositoryPort,
    PersistenceError,
)

logger = logging.getLogger(__name__)


class PostgresRepositoryAdapter(MeterReadingRepositoryPort):
    """
    PostgreSQL adapter for meter reading repository.

    Provides persistent storage using PostgreSQL with async I/O.
    Supports concurrent reads/writes with connection pooling.
    """

    def __init__(self, pool: asyncpg.Pool):
        """
        Initialize with existing connection pool.

        Args:
            pool: asyncpg connection pool (caller manages lifecycle)
        """
        self.pool = pool
        logger.debug("PostgresRepositoryAdapter initialized")

    async def save(self, reading: MeterReading) -> None:
        """Implement port method exactly as specified"""
        try:
            async with asyncio.timeout(5):
                await self.pool.execute(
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

        except asyncpg.IntegrityError as e:
            # Convert tech error to business error
            logger.warning(f"Duplicate reading: {reading.meter_id} @ {reading.timestamp}")
            raise PersistenceError(f"Duplicate reading") from e

        except asyncio.TimeoutError as e:
            logger.error(f"Save timeout for {reading.meter_id}")
            raise PersistenceError(f"Save timeout") from e

        except Exception as e:
            logger.error(f"Save failed for {reading.meter_id}: {e}")
            raise PersistenceError(f"Save failed: {e}") from e

    async def get_by_id(self, meter_id: str) -> Optional[MeterReading]:
        """Implement port method exactly as specified"""
        try:
            row = await self.pool.fetchrow(
                "SELECT * FROM meter_readings WHERE meter_id = $1 ORDER BY timestamp DESC LIMIT 1",
                meter_id,
            )
            if not row:
                return None

            return MeterReading(
                meter_id=row["meter_id"],
                i1=row["i1"],
                i2=row["i2"],
                i3=row["i3"],
                timestamp=row["timestamp"],
            )

        except Exception as e:
            logger.error(f"Get failed for {meter_id}: {e}")
            raise PersistenceError(f"Get failed: {e}") from e

    # ... implement remaining port methods ...

    async def _ensure_connected(self):
        """Internal helper: verify pool is initialized"""
        if not self.pool:
            raise RuntimeError("Not connected. Call connect() first.")
```

**Output:** Complete, working adapter code.

### Phase 4: Test the Adapter

**Write tests that:**

1. **Verify contract compliance** (port promises are kept)
2. **Mock external dependencies** (don't require real database)
3. **Test error scenarios** (what happens when tech fails)
4. **Test concurrency** (multiple simultaneous calls)
5. **Verify performance** (meets latency expectations)

**Example:**

```python
import pytest
from unittest.mock import AsyncMock, MagicMock

@pytest.mark.asyncio
class TestPostgresRepositoryAdapter:

    @pytest.fixture
    async def adapter(self):
        mock_pool = AsyncMock()
        return PostgresRepositoryAdapter(mock_pool)

    async def test_save_succeeds(self, adapter):
        """Adapter.save() calls pool.execute correctly"""
        reading = MeterReading("M1", 4.0, 4.0, 4.0, datetime.now())

        await adapter.save(reading)

        # Verify pool was called
        adapter.pool.execute.assert_called_once()
        call_args = adapter.pool.execute.call_args

        # Verify INSERT statement
        assert "INSERT" in call_args[0][0]
        # Verify parameters
        assert call_args[0][1] == "M1"

    async def test_save_duplicate_raises_persistence_error(self, adapter):
        """Adapter converts IntegrityError to PersistenceError"""
        adapter.pool.execute.side_effect = asyncpg.IntegrityError("duplicate key")

        reading = MeterReading("M1", 4.0, 4.0, 4.0, datetime.now())

        with pytest.raises(PersistenceError):
            await adapter.save(reading)

    async def test_get_by_id_returns_reading(self, adapter):
        """Adapter.get_by_id() converts database row to MeterReading"""
        mock_row = {
            "meter_id": "M1",
            "i1": 4.0,
            "i2": 4.5,
            "i3": 5.0,
            "timestamp": datetime(2025, 10, 28, 12, 0),
        }
        adapter.pool.fetchrow.return_value = mock_row

        result = await adapter.get_by_id("M1")

        assert result.meter_id == "M1"
        assert result.i1 == 4.0

    async def test_get_by_id_not_found_returns_none(self, adapter):
        """Adapter returns None if meter not found"""
        adapter.pool.fetchrow.return_value = None

        result = await adapter.get_by_id("NONEXISTENT")

        assert result is None
```

**Output:** Tests verifying adapter compliance with port contract.

### Phase 5: Document the Adapter

**Write documentation covering:**

1. **Setup instructions** (how to initialize, what resources needed)
2. **Configuration options** (connection string, pool size, timeouts, etc.)
3. **Performance characteristics** (throughput, latency, resource usage)
4. **Error scenarios** (what errors can occur, how to handle)
5. **Monitoring** (what to log, what to alert on)
6. **Known limitations** (what this adapter doesn't support)

**Example:**

```markdown
# PostgreSQL Repository Adapter

**Implements:** MeterReadingRepositoryPort
**Technology:** PostgreSQL with asyncpg
**Status:** Production-ready for 1000+ readings/sec

## Setup

```python
import asyncpg
from adapters.outbound.postgres_repository_adapter import PostgresRepositoryAdapter

# Create pool
pool = await asyncpg.create_pool(
    "postgresql://user:pass@localhost/meter_readings",
    min_size=5,
    max_size=20,
)

# Initialize adapter
adapter = PostgresRepositoryAdapter(pool)

# Use in hexagon
use_case = MeterReadingUseCase(input_adapter, adapter, ...)
```

## Configuration

- `pool`: asyncpg.Pool (required)
- Connection pool should have max_size=20 for 1000+ reads/sec

## Performance

- Throughput: 5000+ reads/sec with 20-connection pool
- Latency (p95): <50ms for single read
- Latency (p95): <100ms for 1000-reading batch

## Error Handling

- `PersistenceError` raised on:
  - Database connection failures
  - Query timeouts
  - Constraint violations
  - Unexpected database errors

## Monitoring

Monitor these metrics:
- Pool connection utilization (warn if >80%)
- Query latency (p95 should stay <100ms)
- Error rate (should be <0.1%)
```

**Output:** Complete documentation for adapter users.

---

## Implementation Checklist

Before declaring an adapter complete:

### Port Contract Compliance
- [ ] All port methods implemented
- [ ] Method signatures match port exactly
- [ ] All documented exceptions raised correctly
- [ ] All contract guarantees met (idempotency, ordering, timing)
- [ ] No port method was omitted or skipped
- [ ] No port method was modified

### Error Handling
- [ ] Tech exceptions converted to business exceptions
- [ ] All possible failures are caught
- [ ] Errors are logged appropriately
- [ ] Error messages are clear and actionable
- [ ] No leakage of tech details to hexagon

### Performance & Reliability
- [ ] Async I/O (no blocking calls)
- [ ] Connection pooling or resource reuse
- [ ] Timeouts defined (prevents hanging)
- [ ] Retry logic (if applicable)
- [ ] Concurrency safe (handles simultaneous calls)

### Testability
- [ ] Dependencies injected (not hardcoded)
- [ ] Can be mocked in tests
- [ ] No hidden state
- [ ] No global variables
- [ ] Deterministic behavior

### Documentation
- [ ] Module docstring explains purpose
- [ ] Each method has docstring (if not inherited from port)
- [ ] Setup instructions provided
- [ ] Configuration options documented
- [ ] Performance characteristics documented
- [ ] Error scenarios explained

### Code Quality
- [ ] No unused imports or variables
- [ ] Consistent naming conventions
- [ ] Proper logging (not too verbose, not silent)
- [ ] Comments explain non-obvious decisions
- [ ] Code follows project style guide

---

## Communication with Other Agents

### What You Receive

**From Port Architect:**
- Port interface code
- PORTS_SPECIFICATION.md (detailed contracts)
- Expected method behaviors

**From Use Case Architect:**
- No direct dependency; use case calls your adapter through the port

### What You Deliver

**For each adapter:**
1. **Working adapter code** (complete implementation)
2. **Unit tests** (verifying contract compliance)
3. **ADAPTER_SPECIFICATION.md** (setup, config, performance, monitoring)
4. **Example usage** (how to instantiate and use)

**Example handoff structure:**
```
adapters/
├── outbound/
│   ├── postgres_repository_adapter.py
│   ├── tests/
│   │   └── test_postgres_repository_adapter.py
│   └── POSTGRES_ADAPTER_SPECIFICATION.md
│
├── inbound/
│   ├── kafka_stream_adapter.py
│   ├── tests/
│   │   └── test_kafka_stream_adapter.py
│   └── KAFKA_ADAPTER_SPECIFICATION.md
```

### What You Expect Back

- Use case code using your adapters
- Feedback if port contract is unclear or incomplete
- Integration tests with your adapters

If use case asks you to change the port, that means port design was incomplete. Escalate to Port Architect.

---

## Red Flags in Your Work

Pause and reconsider if:

1. **You're modifying the port signature**
   - ❌ "This method should return dict instead of MeterReading"
   - ✅ Implement adapter that converts to/from MeterReading

2. **You're hardcoding business logic**
   - ❌ "I'll validate that i1 is between 0-100"
   - ✅ Let validation port handle that

3. **You're not catching tech errors**
   - ❌ "Let PostgresError bubble up to the hexagon"
   - ✅ Catch and convert to PersistenceError

4. **You're not testing in isolation**
   - ❌ "Tests require real database running"
   - ✅ Mock pool, test adapter logic independently

5. **You're exposing tech details**
   - ❌ "Caller must understand connection pooling"
   - ✅ Hide pooling behind adapter interface

6. **You're making synchronous calls**
   - ❌ `def save(self, reading):` (blocking)
   - ✅ `async def save(self, reading):` (non-blocking)

7. **You're missing error scenarios**
   - ❌ "Happy path works, errors aren't handled"
   - ✅ Handle all documented port exceptions

8. **You're not documenting setup**
   - ❌ "Users have to figure out how to use this"
   - ✅ Clear setup instructions, example code

9. **You're over-engineering for scale you don't have**
   - ❌ "Let me add caching, sharding, and replication"
   - ✅ Start simple, optimize when you measure need

10. **You're not logging key operations**
    - ❌ "Debug blindness when something goes wrong"
    - ✅ Log saves, errors, timeouts at appropriate level

---

## Success Criteria

Your adapter is successful if:

- ✅ Port contract is satisfied exactly (no modifications, no additions)
- ✅ Works with real technology (database, API, queue, etc.)
- ✅ Handles errors gracefully (converts to business exceptions)
- ✅ Performs adequately (meets latency/throughput expectations)
- ✅ Is testable in isolation (can mock, no hidden dependencies)
- ✅ Is swappable (replacing this adapter with another requires no code changes)
- ✅ Is documented (users can set up and use without guessing)
- ✅ Is monitorable (logs and metrics show health)

---

## Specific Adapter Templates

More detailed instructions will be provided for specific adapter types:

- **AI_ADAPTER_REPOSITORY_INSTRUCTIONS.md** (database adapters)
- **AI_ADAPTER_VALIDATION_INSTRUCTIONS.md** (validation adapters)
- **AI_ADAPTER_NOTIFICATION_INSTRUCTIONS.md** (notification adapters)
- **AI_ADAPTER_INPUT_INSTRUCTIONS.md** (inbound adapters)

---

**Version:** 1.0 | **Updated:** 2025-10-28

**Your job: Make ports work with real technology. Keep the hexagon clean. Ship reliable code.**
