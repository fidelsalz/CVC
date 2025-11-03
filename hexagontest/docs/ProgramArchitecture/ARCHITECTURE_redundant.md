# Hexagonal Architecture - Meter Reading System

## Project Overview

This project demonstrates **Hexagonal Architecture** (also known as Ports & Adapters pattern) using a meter reading system that processes three-phase electrical current measurements (i1, i2, i3).

**Purpose:** Process meter readings from external data sources while keeping core business logic independent of those data sources.

**Key Benefit:** The application core doesn't know or care where data comes from or where it goes—adapters handle that detail.

---

## Architecture Pattern: Hexagonal (Ports & Adapters)

### What is Hexagonal Architecture?

Hexagonal Architecture isolates the core application logic (business rules) from external dependencies by:

1. **Defining Port Interfaces** - Abstract contracts that the core logic uses
2. **Creating Adapter Implementations** - Concrete implementations of those contracts that bridge to external systems
3. **Inverting Dependencies** - The core logic depends on abstractions (ports), not concrete implementations (adapters)

### Why This Pattern?

| Benefit | How It Works |
|---------|-------------|
| **Testability** | Replace adapters with test doubles (mocks/stubs) without changing core logic |
| **Flexibility** | Swap adapters without touching business code (array → database → API) |
| **Clarity** | Clear boundary between what's "business logic" vs "infrastructure" |
| **Maintainability** | Core logic stays small and focused, easier to understand |
| **Scalability** | Can add new adapters without affecting existing code |

### Visual Model

```
┌─────────────────────────────────────────────────────┐
│                                                     │
│  External Systems (Array, DB, API, Queue, etc)     │
│                                                     │
└────────────────────┬────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────┐
│                                                     │
│  Adapters (Implementations of Ports)                │
│  ├─ Inbound: ArrayMeterReadingAdapter               │
│  └─ Outbound: DatabaseAdapter, NotificationAdapter │
│                                                     │
└────────────────────┬────────────────────────────────┘
                     │
        ┌────────────▼────────────┐
        │   HEXAGON BOUNDARY      │ ◄─ Ports (Interfaces)
        │                         │
        │  ┌──────────────────┐   │
        │  │  MeterReading    │   │ ◄─ Data Models
        │  │  Use Case        │   │
        │  │  (Core Logic)    │   │
        │  └──────────────────┘   │
        │                         │
        └────────────────────────┘
```

---

## Directory Structure

```
hexagontest/
├── ports/                          # HEXAGON BOUNDARY - Interface definitions
│   ├── models.py                   # Data Transfer Objects (MeterReading)
│   ├── inbound/
│   │   └── meter_reading_input_port.py        # Interface for data input
│   └── outbound/
│       ├── meter_reading_repository_port.py   # Interface for data persistence
│       ├── meter_reading_validation_port.py   # Interface for data validation
│       └── meter_reading_notification_port.py # Interface for notifications
│
├── application/                    # CORE LOGIC - Business rules (the hexagon)
│   └── meter_reading_use_case.py   # Process meter readings
│
├── adapters/                       # IMPLEMENTATIONS - Bridge to external systems
│   ├── inbound/
│   │   └── array_meter_reading_adapter.py  # Read from array data source
│   └── outbound/
│       └── [Future: Database, Email, Queue adapters]
│
├── docs/                           # Documentation & Diagrams
│   ├── plantuml.md                 # PlantUML best practices
│   ├── python.md                   # Python coding standards
│   ├── architecture.puml           # Existing architecture diagram
│   ├── hexagon_component.puml      # Component diagram
│   ├── hexagon_classes.puml        # Class diagram
│   └── hexagon_sequence.puml       # Sequence diagram
│
├── main.py                         # Application entry point
├── ARCHITECTURE.md                 # This file
└── README.md                       # Quick start guide
```

### Folder Purposes

| Folder | Purpose | Responsibility |
|--------|---------|-----------------|
| `ports/` | Define interfaces (contracts) | Stability - rarely changes |
| `application/` | Implement business logic | Core logic - no external dependencies |
| `adapters/` | Implement port interfaces | External integrations - changes frequently |
| `docs/` | Diagrams and documentation | Knowledge sharing |

---

## Core Components

### 1. Data Models (`ports/models.py`)

```python
@dataclass
class MeterReading:
    meter_id: str          # Unique meter identifier
    i1: float              # Phase 1 current (Amps)
    i2: float              # Phase 2 current (Amps)
    i3: float              # Phase 3 current (Amps)
    timestamp: datetime    # When reading was taken
```

**Role:** Shared Data Transfer Object (DTO) used across all ports and adapters.

---

### 2. Inbound Ports (`ports/inbound/`)

#### MeterReadingInputPort (`meter_reading_input_port.py`)

```python
class MeterReadingInputPort(ABC):
    @abstractmethod
    def process_reading(self, reading: MeterReading) -> None:
        """Validate meter reading data"""
        pass
```

**Role:** Defines how the application receives meter readings from external sources.

**Implemented by:** `ArrayMeterReadingAdapter`

---

### 3. Outbound Ports (`ports/outbound/`)

These ports define operations the core logic needs, to be implemented by external adapters.

#### MeterReadingRepositoryPort (`meter_reading_repository_port.py`)

```python
class MeterReadingRepositoryPort(ABC):
    @abstractmethod
    def save(self, reading: MeterReading) -> None:
        """Persist reading to storage"""
        pass

    @abstractmethod
    def get_by_id(self, meter_id: str) -> Optional[MeterReading]:
        """Retrieve latest reading"""
        pass
```

**Role:** Define how to persist/retrieve meter readings (database abstraction).

**Future Implementations:**
- PostgreSQL adapter
- MongoDB adapter
- File-based adapter

#### MeterReadingValidationPort (`meter_reading_validation_port.py`)

```python
class MeterReadingValidationPort(ABC):
    @abstractmethod
    def validate(self, reading: MeterReading) -> bool:
        """Validate meter reading data"""
        pass
```

**Role:** Define how to validate reading data beyond basic type checking.

**Future Implementations:**
- Business rules validator (current thresholds, reasonable timestamps)
- Machine learning anomaly detector

#### MeterReadingNotificationPort (`meter_reading_notification_port.py`)

```python
class MeterReadingNotificationPort(ABC):
    @abstractmethod
    def notify_reading_received(self, reading: MeterReading) -> None:
        """Notify on successful receipt"""
        pass

    @abstractmethod
    def notify_anomaly(self, reading: MeterReading, reason: str) -> None:
        """Alert on anomalies"""
        pass
```

**Role:** Define how to notify external systems about events.

**Future Implementations:**
- Email notifications
- SMS alerts
- Webhook calls
- Queue messages

---

### 4. Application Core (`application/meter_reading_use_case.py`)

```python
class MeterReadingUseCase:
    def __init__(self, input_port: MeterReadingInputPort):
        self.input_port = input_port

    def consume_readings(self, readings: List[MeterReading]) -> None:
        """Process multiple meter readings"""
        for reading in readings:
            self._process_single_reading(reading)

    def _process_single_reading(self, reading: MeterReading) -> None:
        # 1. Validate
        self.input_port.process_reading(reading)

        # 2. Calculate (business logic)
        average_current = (reading.i1 + reading.i2 + reading.i3) / 3

        # 3. Log/process result
        print(f"Processed: {reading.meter_id}, Avg: {average_current:.2f}A")
```

**Characteristics:**
- **No external dependencies** - Uses only port abstractions
- **Dependency injection** - Adapters passed in constructor
- **Testable** - Can inject mock adapters for testing
- **Simple and focused** - Only contains business logic

---

### 5. Inbound Adapters (`adapters/inbound/`)

#### ArrayMeterReadingAdapter (`array_meter_reading_adapter.py`)

```python
class ArrayMeterReadingAdapter(MeterReadingInputPort):
    """Reads meter readings from in-memory array"""

    def __init__(self, data: List[dict]):
        self.data = data

    def process_reading(self, reading: MeterReading) -> None:
        """Validate: meter_id exists, currents are numeric"""
        if not reading.meter_id:
            raise ValueError("Meter ID cannot be empty")
        if not all(isinstance(v, (int, float)) for v in [reading.i1, reading.i2, reading.i3]):
            raise ValueError("Current values must be numeric")

    def get_all_readings(self) -> List[MeterReading]:
        """Convert raw array data to MeterReading objects"""
        return [MeterReading(...) for item in self.data]
```

**Role:** Bridge between raw data (array) and the application through the port interface.

**Data Source:**
```python
METER_READINGS_DATA = [
    {"meter_id": "METER-001", "i1": 4.1, "i2": 4.5, "i3": 5.0, "timestamp": "2024-10-27 08:30:00"},
    # ... more readings
]
```

---

## Data Flow

### Normal Execution Flow

```
1. main.py creates ArrayMeterReadingAdapter with METER_READINGS_DATA
                ↓
2. main.py creates MeterReadingUseCase with adapter (dependency injection)
                ↓
3. adapter.get_all_readings() → List[MeterReading]
                ↓
4. use_case.consume_readings(readings)
                ↓
5. For each reading:
   a. Validate: input_port.process_reading(reading)
   b. Calculate: average_current = (i1 + i2 + i3) / 3
   c. Log: print results
```

### Error Handling Flow

```
Invalid Reading
        ↓
input_port.process_reading() raises ValueError
        ↓
Exception propagates to use_case
        ↓
[Future: Could be caught and sent to notification port]
```

---

## Adding New Features

### Scenario 1: Add Database Persistence

**Steps:**

1. **Create adapter implementation:**
   ```python
   # adapters/outbound/postgres_repository_adapter.py
   from ports import MeterReadingRepositoryPort

   class PostgresRepositoryAdapter(MeterReadingRepositoryPort):
       def __init__(self, connection_string: str):
           self.db = PostgreSQL(connection_string)

       def save(self, reading: MeterReading) -> None:
           self.db.insert("meter_readings", reading.to_dict())

       def get_by_id(self, meter_id: str) -> Optional[MeterReading]:
           return self.db.query("SELECT * FROM meter_readings WHERE meter_id = ?", meter_id)
   ```

2. **Update use case to use it:**
   ```python
   # In main.py or a new orchestration layer
   repo = PostgresRepositoryAdapter("postgresql://...")
   use_case = MeterReadingUseCase(input_adapter)
   use_case.set_repository(repo)  # [Future: if implemented]
   ```

3. **No changes needed** to `MeterReadingUseCase` or ports!

### Scenario 2: Add Email Notifications

**Steps:**

1. **Create adapter implementation:**
   ```python
   # adapters/outbound/email_notification_adapter.py
   class EmailNotificationAdapter(MeterReadingNotificationPort):
       def __init__(self, smtp_host: str, from_email: str):
           self.smtp = SMTPClient(smtp_host)
           self.from_email = from_email

       def notify_reading_received(self, reading: MeterReading) -> None:
           self.smtp.send(
               to="admin@example.com",
               subject=f"Reading received: {reading.meter_id}",
               body=f"Current: {reading.i1}, {reading.i2}, {reading.i3}"
           )

       def notify_anomaly(self, reading: MeterReading, reason: str) -> None:
           self.smtp.send(
               to="admin@example.com",
               subject=f"ANOMALY: {reading.meter_id}",
               body=f"Reason: {reason}"
           )
   ```

2. **Inject into use case:** Same pattern as above

3. **No changes needed** to core logic!

### Scenario 3: Switch Data Source from Array to API

1. **Create new adapter:**
   ```python
   # adapters/inbound/api_meter_reading_adapter.py
   class ApiMeterReadingAdapter(MeterReadingInputPort):
       def __init__(self, api_url: str, api_key: str):
           self.api_url = api_url
           self.api_key = api_key

       def process_reading(self, reading: MeterReading) -> None:
           # Same validation logic
           pass

       def get_all_readings(self) -> List[MeterReading]:
           response = requests.get(
               f"{self.api_url}/readings",
               headers={"Authorization": self.api_key}
           )
           return [MeterReading(**item) for item in response.json()]
   ```

2. **In main.py, just swap the adapter:**
   ```python
   # Old: adapter = ArrayMeterReadingAdapter(data)
   # New: adapter = ApiMeterReadingAdapter("https://api.example.com", "key123")

   use_case = MeterReadingUseCase(adapter)  # Everything else stays the same!
   ```

---

## Testing Strategy

### Unit Testing Core Logic

```python
# tests/test_use_case.py
class MockInputPort(MeterReadingInputPort):
    def process_reading(self, reading: MeterReading) -> None:
        # Mock validation - never fails
        pass

def test_consume_readings():
    readings = [
        MeterReading("METER-001", 4.0, 4.0, 4.0, datetime.now()),
        MeterReading("METER-002", 3.0, 3.0, 3.0, datetime.now()),
    ]

    mock_port = MockInputPort()
    use_case = MeterReadingUseCase(mock_port)
    use_case.consume_readings(readings)  # Should process without error

    # Assert: readings were processed correctly
```

### Testing Adapters

```python
# tests/test_array_adapter.py
def test_array_adapter_validation():
    adapter = ArrayMeterReadingAdapter([...])

    invalid_reading = MeterReading("", 4.0, 4.0, 4.0, datetime.now())
    with pytest.raises(ValueError, match="Meter ID cannot be empty"):
        adapter.process_reading(invalid_reading)

def test_array_adapter_conversion():
    raw_data = [
        {"meter_id": "M1", "i1": 4.0, "i2": 4.0, "i3": 4.0, "timestamp": "2024-10-27 08:00:00"}
    ]
    adapter = ArrayMeterReadingAdapter(raw_data)
    readings = adapter.get_all_readings()

    assert len(readings) == 1
    assert readings[0].meter_id == "M1"
    assert readings[0].i1 == 4.0
```

---

## Key Design Decisions

### 1. Why Separate Inbound/Outbound?

**Inbound** (data enters application):
- `MeterReadingInputPort` - How the app receives readings

**Outbound** (data leaves application):
- `MeterReadingRepositoryPort` - Persistence
- `MeterReadingValidationPort` - Validation service
- `MeterReadingNotificationPort` - External notifications

**Benefit:** Asymmetric—input and output may have different adapters and patterns.

### 2. Why Dependency Injection?

Instead of:
```python
class BadUseCase:
    def __init__(self):
        self.adapter = ArrayMeterReadingAdapter([])  # Tightly coupled!
```

We do:
```python
class GoodUseCase:
    def __init__(self, input_port: MeterReadingInputPort):  # Loosely coupled!
        self.input_port = input_port
```

**Benefits:**
- Swap implementations without changing `MeterReadingUseCase`
- Test with mock adapters
- Clear what dependencies exist

### 3. Why DTOs (Data Transfer Objects)?

`MeterReading` is a DTO because:
- It crosses boundaries (adapter → core → outbound)
- It's not a database model, UI model, or API model
- It's a standardized format everyone agrees on
- Changing DB schema doesn't break the core logic

### 4. Why Abstract Base Classes (ABC)?

Port interfaces use ABC because:
- Force implementations to provide all required methods
- IDE/type checker can verify implementations are correct
- Clear contract documentation
- Prevent accidental incomplete implementations

---

## Important Constraints & Assumptions

### Current Limitations

1. **No Database Implementation Yet** - Repository port is defined but not implemented
2. **Minimal Validation** - Only basic type checking in array adapter
3. **No Outbound Implementation** - Validation and notification ports have no adapters yet
4. **No Error Recovery** - Exceptions from validation stop processing
5. **Synchronous Only** - No async/await patterns yet

### Assumptions

1. **Meter IDs are unique** - System assumes each meter has one reading per timestamp
2. **Current values are always numeric** - No special cases like NULL values
3. **Timestamps are parseable** - Expects "%Y-%m-%d %H:%M:%S" format
4. **Three-phase system** - Assumes i1, i2, i3 always exist (no single-phase meters)

### Future Improvements

1. Add database adapter (PostgreSQL, MongoDB)
2. Implement validation logic (business rules)
3. Add notification adapters (email, webhook, queue)
4. Add async processing
5. Add retry/circuit-breaker patterns
6. Add comprehensive error handling
7. Add logging and observability

---

## Running the Application

```bash
# Run the main application
python main.py

# Expected output:
# ================================================================================
# HEXAGONAL ARCHITECTURE - METER READING SYSTEM
# ================================================================================
#
# 1. Creating adapter with meter readings data...
#    ✓ Adapter initialized with 4 readings
#
# 2. Creating use case with dependency injection...
#    ✓ Use case created with adapter as dependency
#
# 3. Processing meter readings...
# ────────────────────────────────────────────────────────────────────────────────
# ✓ Processed: METER-001 | i1=4.1, i2=4.5, i3=5.0 | Avg=4.53A | Time=2024-10-27 08:30:00
# ✓ Processed: METER-002 | i1=4.3, i2=4.4, i3=3.9 | Avg=4.20A | Time=2024-10-27 09:15:00
# ✓ Processed: METER-003 | i1=5.3, i2=5.5, i3=6.0 | Avg=5.60A | Time=2024-10-27 10:45:00
# ✓ Processed: METER-004 | i1=4.7, i2=4.8, i3=4.4 | Avg=4.63A | Time=2024-10-27 11:20:00
# ────────────────────────────────────────────────────────────────────────────────
#
# 4. Processing Summary:
#    ✓ Total readings processed: 4
#    ✓ Architecture: Adapter → Port → Use Case
#
# ================================================================================
```

---

## Visual Diagrams

See the following PlantUML files for visual representations:

- **`hexagon_component.puml`** - Component diagram showing the hexagon and adapters
- **`hexagon_classes.puml`** - Class diagram showing interfaces and implementations
- **`hexagon_sequence.puml`** - Sequence diagram showing runtime flow

---

## Summary

This hexagonal architecture demonstrates:

✓ **Clear separation** between business logic and infrastructure
✓ **Testable code** through dependency injection and ports
✓ **Flexible implementations** - swap adapters without changing core
✓ **Scalable structure** - easy to add new adapters and features
✓ **Well-documented** - clear purpose of each layer

The pattern makes the codebase easier to understand, test, and maintain as it grows.
