# PlantUML Diagrams Reference Guide

Complete visual guide to the hexagonal architecture with ports and adapters for the meter data analytics platform.

---

## 📊 Diagram Overview

### 1. **hexagon-complete-architecture-ports-adapters.puml**
**Purpose**: Complete system overview with all components and data flow

**Shows**:
- External systems (IoT meters, management systems, mobile devices)
- Unified data ingestion port
- API Gateway with decomposer and aggregator
- Both hexagons (Meter Data & Meter Management)
- All secondary ports (repositories, publishers)
- All adapters (InfluxDB, PostgreSQL, Redis, RabbitMQ)
- External infrastructure
- Frontend integration
- Complete data flow paths

**When to use**:
- Get a full system overview
- Understand the complete architecture
- See how all components interact
- Explain the system to stakeholders

**Key insight**: Shows how mixed data is decomposed at the gateway and routed to appropriate hexagons with separate adapters for different concerns.

---

### 2. **hexagon-data-processing-flow.puml**
**Purpose**: Detailed data flow showing the processing sequence from ingestion to frontend display

**Shows**:
- 5-stage flow:
  1. **Unified Ingestion** - Mixed event stream arrival
  2. **Gateway Decomposition** - Event parsing and routing
  3A. **Meter Data Hexagon Processing** - Reading validation, normalization, storage, API response
  3B. **Meter Management Hexagon Processing** - Config validation, state update, health assessment, API response
  4. **Async Event Publishing** - Background processing without blocking frontend
  5. **Frontend Aggregation** - Dashboard display combining both responses

- JSON event examples
- Database persistence for each hexagon
- Direct API responses for immediate frontend display
- Async message queue operations

**When to use**:
- Understand the initial processing flow
- Learn how mixed data is handled
- See which hexagon processes which data
- Understand frontend data availability

**Key insight**: Each hexagon returns data immediately to the frontend (step 3A & 3B), while async processing happens in the background (step 4) without slowing the response.

---

### 3. **hexagon-internal-structure.puml**
**Purpose**: Detailed internal anatomy of each hexagon with all layers

**Shows for each hexagon**:
- **Primary Ports (Driving)**
  - HTTP API endpoints
  - Message queue subscriptions

- **Business Logic Layers**
  - Application Services (orchestration, validation, use cases)
  - Domain Model (entities, value objects, business rules)

- **Secondary Ports (Driven)**
  - Repository interfaces
  - Event/Alert publisher interfaces
  - Cache interfaces

- **Adapters (Concrete implementations)**
  - InfluxDB/PostgreSQL serialization
  - Redis/Message queue implementations
  - Specific technology handling

**When to use**:
- Understand internal hexagon structure
- Learn about ports and adapters pattern
- See the dependency flow (inward toward core)
- Understand testability points

**Key insight**: Shows the clear layering within each hexagon - external dependencies are abstracted as ports, business logic is pure and testable, adapters handle technology concerns.

---

### 4. **hexagon-deployment-architecture.puml**
**Purpose**: Show both current monolithic deployment and future microservices evolution

**Shows**:
- **Phase 1: Monolith**
  - Single process/container
  - Direct method calls between hexagons
  - Shared adapters and infrastructure
  - Fast, simple deployment

- **Phase 2: Microservices (Future)**
  - Separate service containers
  - REST API inter-service communication
  - Kubernetes deployment
  - Database per service
  - Service mesh capabilities
  - Horizontal auto-scaling

**When to use**:
- Plan deployment strategy
- Understand current vs. future state
- Plan migration timeline
- Make scaling decisions

**Key insight**: The hexagonal architecture allows smooth evolution from monolith to microservices without rewriting business logic - only adapters and communication patterns change.

---

## 🔄 Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    EXTERNAL ACTORS                          │
│        IoT Meters | Management Systems | Mobile Apps        │
└─────────────────────────────────────────────────────────────┘
                            ↓
        ┌───────────────────────────────────────┐
        │   UNIFIED DATA INGESTION PORT         │
        │ (Mixed meter readings + management)   │
        └───────────────────────────────────────┘
                            ↓
        ┌───────────────────────────────────────┐
        │     API GATEWAY (FastAPI)             │
        │  - Parse incoming events              │
        │  - Identify event type                │
        │  - Route to hexagons                  │
        │  - Aggregate responses                │
        └───────────────────────────────────────┘
                    ↙                 ↘
    ┌────────────────────┐    ┌────────────────────┐
    │  METER DATA        │    │  METER MANAGEMENT  │
    │   HEXAGON          │    │    HEXAGON         │
    │                    │    │                    │
    │ 1. Validate       │    │ 1. Validate config │
    │ 2. Normalize      │    │ 2. Update device   │
    │ 3. Enrich         │    │ 3. Assess health   │
    │ 4. Persist ──────────→ Adapters ────────┐  │
    │    (InfluxDB)      │    │    (PostgreSQL)   │  │
    │ 5. Return data    │    │ 5. Return device  │  │
    │    IMMEDIATELY ───→ FRONTEND ←───────────   │
    │ 6. Publish event  │    │ 6. Publish alerts│  │
    │    (async)         │    │    (async)       │  │
    └────────────────────┘    └────────────────────┘
                ↓                           ↓
        ┌──────────────────────────────────────────┐
        │       ASYNC MESSAGE QUEUE (RabbitMQ)     │
        │    - Processed reading events            │
        │    - Health alerts                       │
        │    - Config change notifications         │
        └──────────────────────────────────────────┘
                ↓
        ┌──────────────────────────────────────────┐
        │    DOWNSTREAM SERVICES                   │
        │  - Analytics engine                      │
        │  - Reporting service                     │
        │  - Notification service                  │
        │  - Other hexagons (if scaled)            │
        └──────────────────────────────────────────┘
                ↓
        ┌──────────────────────────────────────────┐
        │      FRONTEND (SvelteKit)                │
        │  - Display consumption readings          │
        │  - Show device health status             │
        │  - Allow device configuration            │
        │  - Real-time alerts & updates            │
        └──────────────────────────────────────────┘
```

---

## 🏗️ Ports & Adapters Pattern

### Meter Data Hexagon

**Secondary Ports** (Abstract Contracts):
```
TimeSeriesRepository
├── save(consumption: Consumption)
├── findByMeterId(meterId: UUID)
└── findByTimeRange(meterId, from, to)

CacheRepository
├── cache(key: string, value: object, ttl: Duration)
├── get(key: string)
└── invalidate(pattern: string)

EventPublisher
├── publishMeterReadingProcessed(event)
└── publishAnomalyDetected(event)
```

**Adapter Implementations**:
```
InfluxDBAdapter implements TimeSeriesRepository
RedisAdapter implements CacheRepository
RabbitMQAdapter implements EventPublisher
```

### Meter Management Hexagon

**Secondary Ports** (Abstract Contracts):
```
DeviceRepository
├── save(device: MeterDevice)
├── findById(meterId: UUID)
├── findAll()
└── update(device: MeterDevice)

AlertPublisher
├── publishHealthAlert(alert: HealthAlert)
└── publishFirmwareUpdateRequired(alert: UpdateAlert)
```

**Adapter Implementations**:
```
PostgreSQLAdapter implements DeviceRepository
KafkaAdapter implements AlertPublisher
```

---

## 📈 Internal Hexagon Structure

### Layer 1: Primary Ports (Driving/Input)
- HTTP API controllers
- Message queue subscribers
- Web socket handlers

↓ Inbound traffic ↓

### Layer 2: Business Logic (Core)
- Application Services (use case orchestration)
- Domain Model (business rules, entities, value objects)

↓ Dependency injection to interfaces ↓

### Layer 3: Secondary Ports (Driven/Output)
- Repository interfaces
- Publisher interfaces
- Cache interfaces
- External system interfaces

↓ Implementation via adapters ↓

### Layer 4: Adapters
- Database adapters (InfluxDB, PostgreSQL)
- Cache adapters (Redis)
- Message queue adapters (RabbitMQ, Kafka)
- External API adapters

↓ Technology-specific operations ↓

### Layer 5: External Infrastructure
- Actual databases
- Message queues
- Cache systems
- External APIs

---

## 🔌 Dependency Direction (Critical!)

```
External Systems
        ↑
        │ (adapts to)
    Adapters
        ↑
        │ (implements)
  Ports/Interfaces  ←─── Domain Model depends on
        ↑                 these abstractions
        │ (used by)       ONLY, NOT on adapters
  Domain Model & Services

KEY: Business logic NEVER depends on specific technologies
     Technologies are pluggable via dependency injection
```

---

## 🎯 Key Architecture Patterns

### 1. **Initial Processing Pattern**
- Mixed data arrives at gateway
- Gateway decomposes by type
- Each hexagon processes immediately
- Returns data directly to frontend
- Background async operations happen separately

### 2. **Hexagon Structure Pattern**
- **Inbound**: Primary ports (controllers, subscribers)
- **Core**: Pure business logic (domain model, services)
- **Outbound**: Secondary ports (repository, publisher interfaces)
- **Adapters**: Technology implementations (pluggable)

### 3. **Port & Adapter Pattern**
- Ports define contracts (interfaces)
- Adapters implement contracts
- Core business logic uses ports
- Adapters can be swapped without changing core
- Enables testing with mock adapters

### 4. **Composition Pattern**
- Gateway receives from one hexagon
- Extracts key data
- Combines with data from other hexagon
- Returns unified response to frontend

### 5. **Event Sourcing Pattern**
- Operations publish events
- Events are persisted
- Other services subscribe to events
- Enables audit trail and system integration

---

## 🚀 Scaling Scenarios

### Scenario 1: Increased Meter Readings (High Write Volume)
- **Problem**: InfluxDB bottleneck
- **Solution**:
  - Scale InfluxDB cluster horizontally
  - Add more Meter Data Service replicas
  - Implement write-ahead logging
  - Use time-series sharding by meter

### Scenario 2: Complex Device Queries
- **Problem**: PostgreSQL slow on complex joins
- **Solution**:
  - Add read replicas
  - Implement caching layer
  - Scale Meter Management Service replicas
  - Consider materialized views

### Scenario 3: Real-time Alert Processing
- **Problem**: Alert latency
- **Solution**:
  - Scale alert consumer instances
  - Implement Kafka partitioning by severity
  - Add streaming processors (Kafka Streams)
  - Reduce processing latency

### Scenario 4: Multiple Teams
- **Problem**: Monolith become bottleneck
- **Solution**: Migrate to microservices
  - Extract each hexagon to service
  - Implement service-to-service communication
  - Set up service mesh
  - Implement circuit breakers

---

## 💾 Database Strategies

### Time-Series Database (InfluxDB/TimescaleDB)
**Used by**: Meter Data Hexagon
**Optimizations**:
- Downsampling old data (aggregate to hourly, then daily)
- Time-based retention policies
- Efficient range queries
- Automatic time partitioning
- Write-optimized compression

### Relational Database (PostgreSQL)
**Used by**: Meter Management Hexagon
**Optimizations**:
- Indexes on frequently queried columns (meterId, status)
- Foreign keys for referential integrity
- Transactions for consistency
- Full-text search for device names/locations
- Caching layer for frequently accessed records

### Cache Layer (Redis)
**Used by**: Both hexagons
**Patterns**:
- Cache-aside (check cache, fallback to DB, update cache)
- Write-through (update DB, then cache)
- Cache invalidation on updates
- TTL-based expiration

---

## 🔐 Security Considerations

### At Gateway Level
- JWT token validation
- Role-based access control
- Rate limiting per API key
- Request sanitization
- CORS configuration
- API versioning

### At Adapter Level
- Database connection pooling
- Connection encryption (TLS)
- Credential management (env vars, secrets)
- Query parameterization (prevent SQL injection)
- Input validation before persistence

### At Domain Level
- Business rule validation
- Authorization checks
- Data masking for sensitive fields
- Audit logging of changes

---

## 📊 Monitoring Points

### By Component

**Gateway**:
- Request rate, latency, error rate
- Decomposition success rate
- Response aggregation latency
- Cache hit ratio

**Meter Data Hexagon**:
- Reading ingestion rate
- Validation error rate
- Anomaly detection accuracy
- Database write latency
- Event publishing rate

**Meter Management Hexagon**:
- Device registration rate
- Health check frequency
- Alert generation rate
- Configuration update latency

**Adapters**:
- Database connection pool utilization
- Message queue depth
- Cache hit/miss ratio
- Serialization/deserialization latency

**Infrastructure**:
- Database CPU, memory, disk usage
- Message queue consumer lag
- Cache memory usage
- Network bandwidth

---

## 🧪 Testing Strategy

### Unit Tests (Domain Layer)
- Business logic independent of frameworks
- Mock all external dependencies
- Test domain rules in isolation

### Integration Tests (Application Service)
- Test use case workflows
- Mock adapters
- Verify port contracts

### Contract Tests
- Gateway ↔ Hexagon contracts
- Hexagon ↔ Adapter contracts
- API request/response schemas

### End-to-End Tests
- Full request flow from API to database
- Real external systems (or testcontainers)
- UI automation for critical paths

### Performance Tests
- Load testing on hexagons
- Database query performance
- Cache hit ratio under load
- Message queue throughput

---

## 📚 Documentation Artifacts

1. **ARCHITECTURE-GUIDE.md** - Complete implementation guide with code examples
2. **This file (DIAGRAMS-REFERENCE.md)** - Visual reference and quick lookup
3. **hexagon-complete-architecture-ports-adapters.puml** - Full system diagram
4. **hexagon-data-processing-flow.puml** - Processing sequence
5. **hexagon-internal-structure.puml** - Detailed component view
6. **hexagon-deployment-architecture.puml** - Deployment strategies

---

## 🎓 Learning Path

1. **Start here**: Read this DIAGRAMS-REFERENCE.md
2. **Understand pattern**: Study hexagon-complete-architecture-ports-adapters.puml
3. **Follow data**: Trace through hexagon-data-processing-flow.puml
4. **Deep dive**: Explore hexagon-internal-structure.puml
5. **Plan deployment**: Review hexagon-deployment-architecture.puml
6. **Implement**: Follow code examples in ARCHITECTURE-GUIDE.md

---

## ❓ FAQ

**Q: Why separate ports for each hexagon instead of shared interfaces?**
A: Each hexagon has different persistence needs. Data Hexagon needs time-series optimization; Management Hexagon needs relational complexity. Separate ports allow appropriate database choices.

**Q: Can hexagons communicate directly?**
A: In monolith: yes, via method calls. In microservices: no, via REST APIs with circuit breakers. The port-based design supports both.

**Q: How to handle cross-hexagon transactions?**
A: In monolith: use shared database transactions. In microservices: implement saga pattern for distributed transactions.

**Q: When should we migrate to microservices?**
A: When team > 10 people, release conflicts increase, or specific hexagon has different scaling needs.

**Q: How to test in isolation?**
A: Mock the ports. Domain logic never sees actual adapters, only port abstractions.

---

## 📞 Contact & Questions

For architecture questions or clarifications, refer to the ARCHITECTURE-GUIDE.md which contains detailed code examples for each pattern discussed.
