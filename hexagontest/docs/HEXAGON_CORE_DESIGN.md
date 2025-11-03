# The Hexagon: Core Design Principles

**Document Created:** 2025-10-28
**Focus:** What makes a solid hexagon that scales indefinitely
**Critical:** Get this right, adapters are trivial. Get this wrong, you rewrite everything.

---

## 1. The Hexagon Must Be Port-Driven, Not Adapter-Driven

**The Wrong Way:** Design your use case around what adapters *currently* exist.
```python
class MeterReadingUseCase:
    def __init__(self):
        self.adapter = ArrayMeterReadingAdapter()  # Hardcoded!
        self.db = PostgreSQL(...)                   # Hardcoded!
        self.queue = RabbitMQ(...)                 # Hardcoded!
```
Problem: Adapters are locked in. Want to swap for Kafka? Rewrite the use case. This isn't hexagonal; it's tight coupling.

**The Right Way:** Design around *ports* (abstractions), not adapters. Then inject concrete adapters.
```python
class MeterReadingUseCase:
    def __init__(
        self,
        input_port: MeterReadingInputPort,
        repository_port: MeterReadingRepositoryPort,
        notification_port: MeterReadingNotificationPort,
        validation_port: MeterReadingValidationPort,
    ):
        self.input_port = input_port
        self.repository_port = repository_port
        self.notification_port = notification_port
        self.validation_port = validation_port
```

**Why This Matters:** Today you use array data, PostgreSQL, sync processing, basic validation. Tomorrow you need Kafka, TimescaleDB, async, ML-based validation. With port-driven design, you change zero lines in the use case. With adapter-driven design, you rewrite everything. **The hexagon's entire value comes from depending on abstractions, not concrete implementations.**

---

## 2. Ports Must Reflect Business Capabilities, Not Technology Choices

**Wrong Design:** Ports named after technology.
```python
class PostgresRepositoryPort(ABC):  # ❌ Name binds to database choice
    @abstractmethod
    def execute_query(self, sql: str):
        pass

class KafkaInputPort(ABC):  # ❌ Name binds to message broker
    @abstractmethod
    def consume_messages(self):
        pass
```

**Right Design:** Ports named after business capabilities.
```python
class MeterReadingRepositoryPort(ABC):  # ✅ What does it do?
    @abstractmethod
    def save(self, reading: MeterReading) -> None:
        """Persist a reading"""
        pass

    @abstractmethod
    def get_by_id(self, meter_id: str) -> Optional[MeterReading]:
        """Retrieve a reading"""
        pass

class MeterReadingInputPort(ABC):  # ✅ What does it do?
    @abstractmethod
    def process_reading(self, reading: MeterReading) -> None:
        """Validate and process a reading"""
        pass
```

**Why:** Business capabilities are stable. Technology is volatile. If you name ports by technology, you're coupling the hexagon to implementation details. A "repository" capability exists regardless of whether you use Postgres, MongoDB, or files. A "process reading" capability exists whether data comes from arrays, Kafka, REST APIs, or MQTT. **Stable business abstractions survive tech changes. Technology abstractions require rewrites.**

---

## 3. Ports Must Define the Complete Contract Upfront

**Incomplete Contract (Bad):**
```python
class MeterReadingRepositoryPort(ABC):
    @abstractmethod
    def save(self, reading: MeterReading) -> None:
        pass
    # Missing: get_by_id, delete, list, update, search...
```

Problem: You discover missing methods later. Add `get_by_id`, suddenly all adapters break. Redesign happens during implementation, not design.

**Complete Contract (Good):**
```python
class MeterReadingRepositoryPort(ABC):
    """Repository for persisting and retrieving meter readings"""

    @abstractmethod
    def save(self, reading: MeterReading) -> None:
        """Persist a single reading"""
        pass

    @abstractmethod
    def get_by_id(self, meter_id: str) -> Optional[MeterReading]:
        """Get latest reading for a meter"""
        pass

    @abstractmethod
    def get_readings_range(
        self, meter_id: str, start: datetime, end: datetime
    ) -> List[MeterReading]:
        """Get readings within time range (for analytics)"""
        pass

    @abstractmethod
    def delete_before(self, cutoff_date: datetime) -> int:
        """Delete old readings (for data retention)"""
        pass

    @abstractmethod
    def exists(self, meter_id: str, timestamp: datetime) -> bool:
        """Check if reading exists (prevent duplicates)"""
        pass
```

**Why:** Discover needed methods *during design*, not during implementation. Think about how the use case will query data. Will you need time ranges? Deletions? Existence checks? Define them in the port before any adapter exists. This makes ports stable; changes happen rarely. **The hexagon's stability comes from complete contracts. Incomplete contracts force redesigns.**

---

## 4. Ports Must Support Concurrency and Async from Day One

**Wrong (Synchronous Contract):**
```python
class MeterReadingRepositoryPort(ABC):
    @abstractmethod
    def save(self, reading: MeterReading) -> None:  # Blocking!
        pass
```

Problem: At 1000+ meters, this blocks. You can't process 10 readings concurrently if `save()` is synchronous. Redesign required later.

**Right (Asynchronous Contract):**
```python
class MeterReadingRepositoryPort(ABC):
    @abstractmethod
    async def save(self, reading: MeterReading) -> None:  # Non-blocking!
        pass

    @abstractmethod
    async def get_by_id(self, meter_id: str) -> Optional[MeterReading]:
        pass
```

**Implementation Can Be Flexible:**
```python
# Adapter can wrap sync code if needed
class PostgresRepositoryAdapter(MeterReadingRepositoryPort):
    async def save(self, reading: MeterReading) -> None:
        # Async wrapper around sync code (thread pool)
        await asyncio.to_thread(self._save_sync, reading)

    def _save_sync(self, reading: MeterReading):
        # Synchronous implementation
        self.pool.execute("INSERT INTO...", ...)
```

**Why:** A synchronous port can only ever have synchronous adapters. An async port can have async adapters *or* wrapped sync adapters. You're not committing to async implementation; you're enabling async scalability. **Choose async ports even if today's adapters are sync. You remove the scaling bottleneck from day one.**

---

## 5. Ports Must Separate Concerns, Not Implementations

**Wrong Separation (Too Many Ports):**
```python
class SavePort(ABC):          # ❌ Just save
    @abstractmethod
    def save(self, reading): pass

class QueryPort(ABC):         # ❌ Just query
    @abstractmethod
    def query(self, id): pass

class DeletePort(ABC):        # ❌ Just delete
    @abstractmethod
    def delete(self, id): pass
```

Problem: Too granular. Use case becomes bloated with injected dependencies. Hard to test.

**Wrong Separation (Too Few Ports):**
```python
class DatabasePort(ABC):      # ❌ Too generic
    @abstractmethod
    def execute(self, sql): pass
```

Problem: Not abstracted. Use case couples to SQL details.

**Right Separation (Business Concerns):**
```python
class MeterReadingRepositoryPort(ABC):
    """Persist and retrieve readings"""
    async def save(self, reading): pass
    async def get_by_id(self, meter_id): pass
    async def get_readings_range(self, meter_id, start, end): pass

class MeterReadingValidationPort(ABC):
    """Validate readings against business rules"""
    async def validate(self, reading) -> bool: pass

class MeterReadingNotificationPort(ABC):
    """Notify about readings and anomalies"""
    async def notify_reading_received(self, reading): pass
    async def notify_anomaly(self, reading, reason): pass
```

**Why:** Each port represents a *capability* the use case needs. Separating by concern (persistence, validation, notification) keeps adapters focused. A single adapter implements one capability well. **Too many ports = complexity. Too few = coupling. Right separation = flexibility.**

---

## 6. The Use Case Must Orchestrate, Not Validate

**Wrong (Use Case Does Validation):**
```python
class MeterReadingUseCase:
    async def process_reading(self, reading: MeterReading):
        # Use case has validation logic baked in
        if not reading.meter_id:
            raise ValueError("Meter ID required")
        if reading.i1 < 0 or reading.i1 > 100:
            raise ValueError("i1 out of range")
        if reading.i2 < 0 or reading.i2 > 100:
            raise ValueError("i2 out of range")
        # ... 20 more validation rules
        await self.repository.save(reading)
```

Problem: Validation rules are hardcoded. Change business rules? Rewrite use case. Scale validation to ML model? Rewrite use case. This mixes business logic with infrastructure concerns.

**Right (Use Case Orchestrates, Port Validates):**
```python
class MeterReadingUseCase:
    def __init__(
        self,
        input_port: MeterReadingInputPort,
        repository_port: MeterReadingRepositoryPort,
        validation_port: MeterReadingValidationPort,  # Delegated!
        notification_port: MeterReadingNotificationPort,
    ):
        self.input_port = input_port
        self.repository_port = repository_port
        self.validation_port = validation_port
        self.notification_port = notification_port

    async def process_reading(self, reading: MeterReading):
        # 1. Input validation (basic type checks, port's job)
        self.input_port.process_reading(reading)

        # 2. Business validation (delegate to validation port)
        is_valid = await self.validation_port.validate(reading)
        if not is_valid:
            await self.notification_port.notify_anomaly(reading, "Validation failed")
            return

        # 3. Persist
        await self.repository_port.save(reading)

        # 4. Notify
        await self.notification_port.notify_reading_received(reading)
```

**Why:** Use case becomes a thin orchestrator: "Get from input → validate → save → notify." Validation logic lives in an adapter implementing `MeterReadingValidationPort`. Today it's simple rules. Tomorrow it's ML. Day after, it's a third-party service. The use case doesn't care. **The hexagon's core logic should be 20 lines, not 200. Everything else is orchestration.**

---

## 7. Business Logic Must Be Technology-Agnostic

**Wrong (Hardcoded Business Logic Mixed with Tech):**
```python
class MeterReadingUseCase:
    async def process_reading(self, reading: MeterReading):
        # Business logic mixed with async/await (tech detail)
        async with asyncio.timeout(5):  # ❌ Tech concern
            try:
                await self.repository.save(reading)
            except asyncpg.IntegrityError:  # ❌ Database-specific
                logging.error("Duplicate reading")  # ❌ Tech concern
```

**Right (Pure Business Logic):**
```python
class MeterReadingUseCase:
    async def process_reading(self, reading: MeterReading):
        # Pure business: validate, calculate, orchestrate
        is_valid = await self.validation_port.validate(reading)
        if not is_valid:
            return

        avg_current = (reading.i1 + reading.i2 + reading.i3) / 3

        await self.repository_port.save(reading)
        await self.notification_port.notify_reading_received(reading)
```

**Timeouts, retries, error handling → adapters handle it:**
```python
# In adapter, not use case
class PostgresRepositoryAdapter(MeterReadingRepositoryPort):
    async def save(self, reading: MeterReading) -> None:
        try:
            async with asyncio.timeout(5):  # ✅ Timeout in adapter
                await self.pool.execute("INSERT...", ...)
        except asyncpg.IntegrityError:  # ✅ Handle duplicate in adapter
            # Retry logic, logging, circuit breaker → adapter's job
            logger.warning(f"Duplicate: {reading.meter_id}")
            raise
```

**Why:** Business logic should be readable by non-engineers. "Validate, calculate, save, notify" is business. Timeouts, retries, connection pools, logging levels are tech. Keep them separate. **If your use case mentions async, databases, or frameworks, you've leaked infrastructure into the hexagon.**

---

## 8. Data Models Are the Hexagon's Boundary

**The DTO (Data Transfer Object) is Sacred:**
```python
@dataclass
class MeterReading:
    meter_id: str
    i1: float
    i2: float
    i3: float
    timestamp: datetime
```

This dataclass crosses the hexagon boundary. **Rules:**
- **Never add fields that are adapter-specific.** Don't add `db_id` (PostgreSQL field), `kafka_offset` (Kafka field), `cache_key` (Redis field). These are implementation details.
- **Never add methods that violate separation.** Don't add `save()`, `validate()`, `serialize()`. Those are adapter concerns.
- **Keep it minimal and stable.** Every field should represent core business data. If you're tempted to add a field, ask: "Is this business data or implementation detail?"

**Good Model (Stable):**
```python
@dataclass
class MeterReading:
    meter_id: str           # Business data
    i1: float               # Business data
    i2: float               # Business data
    i3: float               # Business data
    timestamp: datetime     # Business data
```

**Bad Model (Leaking Implementation):**
```python
@dataclass
class MeterReading:
    meter_id: str
    i1: float
    i2: float
    i3: float
    timestamp: datetime
    id: int                 # ❌ Database field
    created_at: datetime    # ❌ Infrastructure field
    hash: str               # ❌ Cache field

    def save(self):         # ❌ Adapter method
        pass
```

**Why:** The DTO is the contract between hexagon and adapters. If it changes, all adapters break. Keep it focused on business data. **If your data model is stable for 3 years while adapters change 10 times, you've designed the hexagon correctly.**

---

## 9. Error Handling Must Respect Boundaries

**Wrong (Adapter Errors Leak Into Use Case):**
```python
class MeterReadingUseCase:
    async def process_reading(self, reading: MeterReading):
        try:
            await self.repository_port.save(reading)
        except asyncpg.IntegrityError:  # ❌ PostgreSQL error in use case!
            # Use case shouldn't know about asyncpg
            pass
        except Exception as e:
            # Too generic, couples to adapter implementation
            pass
```

**Right (Adapter Errors Stay in Adapter, Use Case Handles Business Errors):**
```python
# In port: Define business exceptions only
class ValidationFailedError(Exception):
    """Raised when reading fails business validation"""
    pass

class PersistenceError(Exception):
    """Raised when reading cannot be persisted"""
    pass

# In use case: Handle business errors
class MeterReadingUseCase:
    async def process_reading(self, reading: MeterReading):
        try:
            is_valid = await self.validation_port.validate(reading)
            if not is_valid:
                raise ValidationFailedError("Invalid reading")

            await self.repository_port.save(reading)
        except ValidationFailedError as e:
            await self.notification_port.notify_anomaly(reading, str(e))
        except PersistenceError as e:
            # Business decision: log and retry later
            logger.error(f"Cannot persist: {e}")

# In adapter: Handle tech errors, convert to business errors
class PostgresRepositoryAdapter(MeterReadingRepositoryPort):
    async def save(self, reading: MeterReading) -> None:
        try:
            async with asyncio.timeout(5):
                await self.pool.execute("INSERT...", ...)
        except asyncpg.IntegrityError as e:
            # PostgreSQL error → convert to business error
            raise PersistenceError(f"Duplicate reading: {reading.meter_id}") from e
        except asyncio.TimeoutError as e:
            # Timeout error → convert to business error
            raise PersistenceError(f"Save timeout for {reading.meter_id}") from e
```

**Why:** Use case depends on business exceptions (validation, persistence). Adapters handle tech exceptions (database errors, network timeouts) and convert them to business exceptions. The hexagon never knows about PostgreSQL, Kafka, or HTTP errors. **Boundary respect means tech errors stop at the adapter wall; only business errors enter the core.**

---

## 10. The Hexagon's Test Surface Should Be Simple

**If Your Use Case Is Hard to Test, You've Built It Wrong:**

```python
# Easy to test (right design)
async def test_process_reading():
    mock_input = MockInputPort()
    mock_repo = MockRepositoryPort()
    mock_validation = MockValidationPort()
    mock_notification = MockNotificationPort()

    use_case = MeterReadingUseCase(
        mock_input, mock_repo, mock_validation, mock_notification
    )

    reading = MeterReading("M1", 4.0, 4.0, 4.0, datetime.now())
    await use_case.process_reading(reading)

    # Assert: mocks were called correctly
    assert mock_repo.save_called_with(reading)
    assert mock_notification.notify_called_once()
```

vs.

```python
# Hard to test (wrong design)
# - Hardcoded adapters: Can't replace with mocks
# - Database dependencies: Tests require real DB
# - Async complexity: 200 lines of setup
# - Tech details in core: Testing requires mocking frameworks, timeouts, etc.
```

**Why:** A well-designed hexagon has clear boundaries. Testing is trivial: inject mocks, call method, verify calls. If testing requires Docker, databases, or complex setup, you've embedded infrastructure in the core. **If you can't write 10 lines of test code, the hexagon is too coupled.**

---

## Summary: The Hexagon's One Job

**The hexagon has one responsibility: orchestrate capabilities to achieve business goals.**

```python
class MeterReadingUseCase:
    """
    Orchestrate meter reading processing:
    1. Receive reading (input port)
    2. Validate (validation port)
    3. Persist (repository port)
    4. Notify (notification port)
    """

    async def process_reading(self, reading: MeterReading):
        # 15-20 lines of pure orchestration
        self.input_port.process_reading(reading)  # Input validation
        is_valid = await self.validation_port.validate(reading)  # Business validation
        if not is_valid:
            await self.notification_port.notify_anomaly(reading, "Invalid")
            return
        await self.repository_port.save(reading)  # Persist
        await self.notification_port.notify_reading_received(reading)  # Notify
```

**Get This Right:**
- ✅ Port-driven, not adapter-driven
- ✅ Business-named ports, not tech-named
- ✅ Complete contracts upfront
- ✅ Async from day one
- ✅ Proper separation of concerns
- ✅ Delegate to ports, don't hardcode
- ✅ Technology-agnostic logic
- ✅ Stable data models
- ✅ Business exception boundaries
- ✅ Simple testing

**And You Get:**
- Adapters are trivial—swap them anytime
- Scalability is baked in—no rewrites needed
- Testing is simple—mock ports, verify calls
- Code survives 5-year tech changes—because core doesn't depend on tech

**The hexagon is your insurance policy. Build it right.**

---

**Version:** 1.0 | **Updated:** 2025-10-28 | **This is where scalability begins.**
