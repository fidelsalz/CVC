# Hexagonal Architecture: Key Takeaways
## Meter Data Analytics Platform with Ports & Adapters

---

## 🎯 Core Insight: Mixed Data Processing

Your unique requirement is **mixed meter data** (readings + management) arriving in a **single stream**, with each hexagon providing **immediate initial processing** to the frontend.

```
Single Mixed Event Stream
        ↓
   Gateway Decomposes
        ↓
   Two Parallel Hexagons
        ├─ Meter Data Hexagon → Returns readings immediately
        └─ Meter Management Hexagon → Returns device info immediately
        ↓
   Frontend Gets Both Response Sets
        ↓
   Async Events Published in Background (non-blocking)
```

This design ensures:
- ✅ Fast, responsive frontend (no waiting for other hexagon)
- ✅ Asynchronous operations don't slow down primary response path
- ✅ Clean separation: Data vs. Management concerns

---

## 🏛️ Architecture Foundation: Ports & Adapters

### The Three Critical Layers

```
┌────────────────────────────────────┐
│   PORTS (Abstract Contracts)       │ ← Define what you need
│  (repositories, publishers, etc)   │
└────────────────────────────────────┘
              ↑
              │ implemented by
              ↓
┌────────────────────────────────────┐
│  CORE BUSINESS LOGIC               │ ← Pure, testable logic
│  (domain model, services)          │
└────────────────────────────────────┘
              ↓
              │ depends on
              ↑
┌────────────────────────────────────┐
│   ADAPTERS (Concrete Implementations)│ ← Pluggable tech
│  (InfluxDB, PostgreSQL, Redis)     │
└────────────────────────────────────┘
```

**Key Principle**: Business logic depends on PORTS (interfaces), not ADAPTERS (implementations)

---

## 📊 Two Hexagons, Two Technologies

### Meter Data Hexagon
- **What**: Time-series measurements (consumption, quality)
- **How**: Validate → Normalize → Persist → Return to frontend
- **Tech**: InfluxDB (optimized for high-write, time-range queries)
- **Response**: Consumption readings with quality scores

### Meter Management Hexagon
- **What**: Device lifecycle, health, firmware, configuration
- **How**: Validate → Update → Assess health → Return to frontend
- **Tech**: PostgreSQL (optimized for relationships, transactions)
- **Response**: Device status with health information

---

## 🔌 Ports: The Contracts

### Meter Data Hexagon Ports
```python
TimeSeriesRepository          CacheRepository           EventPublisher
├─ save(reading)            ├─ cache(key, value, ttl) ├─ publishReading()
├─ findByMeterId(id)        ├─ get(key)                └─ publishAnomaly()
├─ findByTimeRange(t1, t2)  └─ invalidate(pattern)
└─ aggregateByPeriod(p)
```

### Meter Management Hexagon Ports
```python
DeviceRepository            AlertPublisher
├─ save(device)             ├─ publishHealthAlert()
├─ findById(id)             └─ publishFirmwareUpdate()
├─ findAll()
└─ update(device)
```

**These ports are the CONTRACT** - adapters implement these contracts, business logic uses these contracts.

---

## 🔄 Data Flow: The Money Shot

```
1. INGESTION
   Device sends: { meterId: '12345', consumption: 45.2, firmware: 'v2.1' }

2. GATEWAY RECEIVES
   Identifies this is mixed data

3. DECOMPOSITION
   Splits into:
   ├─ Reading data → Meter Data Hexagon
   └─ Firmware data → Meter Management Hexagon

4. PARALLEL PROCESSING (IMMEDIATE RETURN)

   Data Hexagon:
   ├─ Validate: ✓ Reading is valid
   ├─ Normalize: Convert to kWh
   ├─ Persist: Save to InfluxDB
   └─ Return: { "consumption": 45.2, "quality": "HIGH" }

   Management Hexagon:
   ├─ Validate: ✓ Firmware version is valid
   ├─ Update: Device.firmware = v2.1
   ├─ Persist: Save to PostgreSQL
   └─ Return: { "firmware": "v2.1", "status": "OK" }

5. GATEWAY AGGREGATES
   Combines both responses

6. FRONTEND RECEIVES
   { consumption: 45.2, firmware: "v2.1", ... }

7. ASYNC (BACKGROUND, NON-BLOCKING)
   ├─ Data Hexagon publishes: "MeterReadingProcessed" event
   ├─ Management Hexagon publishes: "DeviceConfigUpdated" event
   └─ Other services subscribe and process
```

---

## 💾 Technology Choices: Why This Stack?

### InfluxDB for Meter Data
✓ **Designed for**: Time-series data (millions of points)
✓ **Good at**: Fast writes, efficient time-range queries
✓ **Perfect for**: "Give me all readings for device X between time A and B"
✗ **Bad at**: Complex joins, relational queries

### PostgreSQL for Device Management
✓ **Designed for**: Relational data (devices, versions, locations)
✓ **Good at**: Complex queries, transactions, relationships
✓ **Perfect for**: "Give me all devices at location Y with firmware version < 2.0"
✗ **Bad at**: High-write time-series, real-time streaming

### Redis for Shared Cache
✓ **Fast**: In-memory lookups (microseconds)
✓ **Flexible**: Works with both time-series and relational
✓ **Patterns**: Cache-aside, write-through, TTL expiration
✓ **Shared**: Both hexagons can use

### RabbitMQ/Kafka for Events
✓ **Reliable**: Messages are persisted
✓ **Async**: Non-blocking operation
✓ **Scalable**: Multiple consumers can subscribe
✓ **Decoupled**: Hexagons don't need to know about each other's events

---

## 🏗️ Layer Structure Inside Each Hexagon

```
┌─────────────────────────────────────────┐
│ 1. PRIMARY PORTS (Driving/Input)        │
│    - HTTP API controllers               │
│    - Message queue subscribers          │
│    Route: External → Hexagon            │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│ 2. BUSINESS LOGIC (Core)                │
│    - Application Services               │
│    - Domain Model (entities, rules)     │
│    Pure logic, NO external dependencies │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│ 3. SECONDARY PORTS (Driven/Output)      │
│    - Repository interfaces              │
│    - Publisher interfaces               │
│    - Cache interfaces                   │
│    Define: "What we need from outside"  │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│ 4. ADAPTERS (Implementations)           │
│    - Database adapters                  │
│    - Cache adapters                     │
│    - Event queue adapters               │
│    Implement: Port contracts            │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│ 5. EXTERNAL INFRASTRUCTURE              │
│    - Actual databases                   │
│    - Actual message queues              │
│    - Actual cache systems               │
└─────────────────────────────────────────┘
```

**Critical**: The business logic in layer 2 ONLY knows about layer 3 (ports).
It never sees adapters, databases, or frameworks.

---

## 🧪 Testability: A Main Benefit

### Domain Logic (Easiest)
```python
def test_reading_is_anomalous():
    reading = Consumption(value=100.0, std_dev=2.5)  # > 2 sigma
    assert reading.is_anomaly() == True
```
✓ No databases, no frameworks, just pure logic

### Application Services (Easy)
```python
def test_process_reading():
    mock_repo = Mock(spec=TimeSeriesRepository)
    service = MeterDataAnalytics(mock_repo)

    result = service.process_reading(event)

    mock_repo.save.assert_called_once()  # Verify contract
    assert result.value == expected
```
✓ Mock the ports, test the behavior

### Adapters (Medium)
```python
def test_influxdb_serialization():
    adapter = InfluxDBAdapter(test_client)
    consumption = Consumption(...)

    adapter.save(consumption)

    # Verify correct InfluxDB line protocol generated
    assert test_client.write_called_with(...)
```
✓ Test technology-specific serialization

### End-to-End (Hard)
```python
def test_full_request_flow():
    # Use real databases (or testcontainers)
    # Send request through gateway
    # Verify both hexagons processed correctly
    # Check frontend response
```
✓ Full integration test

---

## 🚀 Scaling Strategy

### Current State (Monolith)
```
Single Process
├─ Gateway
├─ Data Hexagon (1 instance)
├─ Management Hexagon (1 instance)
└─ Shared: Cache, Message Queue, Databases
```

**When bottleneck**: One hexagon is slow, whole system suffers

### Future State (Microservices)
```
API Gateway Service (scales 1-20 instances)
├─ Data Service (scales 1-10 instances)
│  └─ InfluxDB cluster (distributed)
├─ Management Service (scales 1-5 instances)
│  └─ PostgreSQL (with read replicas)
└─ Shared: Redis cluster, Kafka cluster
```

**NO REWRITE**: Same business logic, just deployed separately!

### Migration Path
1. ✅ Design with ports (✓ you've done this)
2. Extract to separate services (add HTTP adapters)
3. Deploy separately (Kubernetes)
4. Add service mesh (Istio) for reliability
5. Implement circuit breakers and retries

---

## ⚠️ Common Pitfalls (Avoid These!)

### ❌ DON'T: Import adapters in domain logic
```python
# WRONG!
from adapters import InfluxDBAdapter
class Service:
    def process(self):
        db = InfluxDBAdapter()  # ← Tightly coupled!
```

### ✅ DO: Inject ports as dependencies
```python
# CORRECT!
class Service:
    def __init__(self, repository: TimeSeriesRepository):  # Interface!
        self.repository = repository
```

### ❌ DON'T: Share database tables between hexagons
```sql
-- WRONG!
-- Meter Data Hexagon uses consumption table
-- Meter Management Hexagon also uses consumption table
-- Now they're coupled!
```

### ✅ DO: Each hexagon owns its schema
```sql
-- Meter Data Hexagon
CREATE TABLE meter_readings (...)

-- Meter Management Hexagon
CREATE TABLE devices (...)

-- If you need data from other hexagon:
-- Consume events or call API
```

### ❌ DON'T: Make synchronous calls mandatory
```python
# WRONG!
frontend_response = {
    "readings": get_readings(),  # Wait for Data Hexagon
    "device_info": get_device_info()  # Then wait for Management
}
```

### ✅ DO: Return immediately, publish events async
```python
# CORRECT!
frontend_response = {
    "readings": get_readings(),  # Return immediately
    "device_info": get_device_info()  # Return immediately
}
# In background (non-blocking):
publish_meter_event(reading)
publish_device_event(device)
```

---

## 📋 Implementation Checklist

### Architecture Setup
- [ ] Define ports (interfaces) for each hexagon
- [ ] Separate domain model (entities, value objects)
- [ ] Create application service layer
- [ ] Implement adapters for each technology

### Gateway Implementation
- [ ] Mixed event ingestion endpoint
- [ ] Request decomposition logic
- [ ] Routing to appropriate hexagons
- [ ] Response aggregation
- [ ] Error handling across hexagons

### Data Hexagon
- [ ] InfluxDB adapter implementation
- [ ] Time-series repository contract
- [ ] Consumption entity and domain logic
- [ ] Anomaly detection algorithms
- [ ] Data validation and normalization

### Management Hexagon
- [ ] PostgreSQL adapter implementation
- [ ] Device repository contract
- [ ] MeterDevice entity and domain logic
- [ ] Health assessment algorithms
- [ ] Configuration validation

### Frontend Integration
- [ ] GET /api/meters/{id}/data endpoint
- [ ] GET /api/meters/{id}/management endpoint
- [ ] Dashboard display logic
- [ ] Real-time updates (WebSocket/SSE)

### Infrastructure
- [ ] InfluxDB setup (time-series)
- [ ] PostgreSQL setup (relational)
- [ ] Redis setup (cache)
- [ ] RabbitMQ/Kafka setup (events)
- [ ] API Gateway setup (FastAPI)

### Testing
- [ ] Domain logic unit tests
- [ ] Application service tests
- [ ] Adapter integration tests
- [ ] End-to-end gateway tests
- [ ] API contract tests

### Monitoring
- [ ] Metrics collection (Prometheus)
- [ ] Distributed tracing (Jaeger)
- [ ] Logging (ELK/Loki)
- [ ] Alerting (degradation detection)

---

## 💡 Pro Tips

### 1. Dependency Injection is Your Friend
```python
# Container sets up all dependencies
container = Container()
gateway = container.get_gateway()
# All hexagons and adapters are injected
# Easy to swap adapters in tests
```

### 2. Use DTOs at Boundaries
```python
# Domain model (pure business)
@dataclass
class Consumption:
    meter_id: UUID
    value: Decimal
    # No JSON, no serialization

# DTO for API response
class ConsumptionResponseDTO:
    meter_id: str
    value: float
    # JSON serializable
```

### 3. Versioning Your Ports
```python
# v1 of TimeSeriesRepository
class TimeSeriesRepository:
    def save(self, consumption: Consumption) -> None: ...
    def find_by_meter_id(self, meter_id: UUID) -> List[Consumption]: ...

# Later: add v2 without breaking v1
class TimeSeriesRepositoryV2(TimeSeriesRepository):
    # New methods
    def bulk_save(self, consumptions: List[Consumption]) -> None: ...
```

### 4. Event Sourcing Pattern
```python
# Instead of updating state directly:
device.status = "OFFLINE"
device.save()

# Publish an event:
event = DeviceOfflineEvent(device_id=device.id, timestamp=now())
event_publisher.publish(event)

# Other services react to event
# Audit trail is automatically created
```

### 5. Circuit Breaker for Resilience
```python
# If Data Hexagon is slow, don't hang the whole system
@circuit_breaker(fail_threshold=5, timeout=30)
def get_readings(meter_id):
    return data_hexagon.get_readings(meter_id)

# Returns cached data or default if breaker is open
```

---

## 📚 Key Files to Study

1. **README.md** - Overview and navigation
2. **ARCHITECTURE-GUIDE.md** - Full code examples
3. **hexagon-complete-architecture-ports-adapters.puml** - Full system
4. **hexagon-internal-structure.puml** - Layer details
5. **hexagon-data-processing-flow.puml** - Request flow

---

## 🎓 Key Concepts Recap

| Concept | Definition | Example |
|---------|-----------|---------|
| **Port** | Abstract interface for external systems | `TimeSeriesRepository` interface |
| **Adapter** | Concrete implementation of a port | `InfluxDBAdapter` implements `TimeSeriesRepository` |
| **Primary Port** | Inbound (driving) - how external actors call you | HTTP API endpoint, Message queue |
| **Secondary Port** | Outbound (driven) - how you call external systems | Database repository, Event publisher |
| **Hexagon** | Complete business domain with core logic | Meter Data Hexagon, Meter Management Hexagon |
| **Domain Model** | Pure business logic, no framework dependencies | `Consumption` entity, `MeterDevice` entity |
| **Application Service** | Use case orchestration, transaction management | `MeterDataAnalytics`, `MeterManagementService` |
| **Dependency Inversion** | Business logic depends on abstractions, not concrete implementations | `Service` depends on `Port`, not `Adapter` |

---

## 🔮 Future Considerations

### When to Migrate to Microservices
- Team size > 10 people
- Release conflicts (multiple teams waiting on deployments)
- One hexagon has different scaling needs
- Different deployment frequencies needed

### How to Migrate (With This Architecture)
- No rewrite of business logic needed
- Just extract hexagon to separate service
- Add HTTP adapter layer for service-to-service
- Use message queue for async communication
- Deploy separately with Kubernetes

### Monitoring & Operations
```
Per Hexagon:
- Request rate, latency, error rate
- Database query performance
- Cache hit ratio

Per Adapter:
- Connection pool utilization
- Serialization overhead
- Network latency

Infrastructure:
- Database CPU/Memory/Disk
- Message queue depth
- Cache memory usage
```

---

## ✅ Summary

Your architecture is:
- ✅ **Clear**: Mixed data decomposed immediately
- ✅ **Responsive**: Frontend gets data without waiting
- ✅ **Separated**: Data vs. Management concerns
- ✅ **Testable**: Each layer independently testable
- ✅ **Flexible**: Swap adapters, scale independently
- ✅ **Production-ready**: Uses proven patterns
- ✅ **Scalable**: Path to microservices when needed

**Start with the monolith, grow to microservices when needed.** The architecture supports both!

---

**Start building! 🚀**

Need code examples? → See ARCHITECTURE-GUIDE.md
Need visual reference? → See DIAGRAMS-REFERENCE.md
Need to understand a specific layer? → See hexagon-internal-structure.puml

