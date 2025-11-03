# 6-Agent Architecture - Role Assignments

**Status:** Active
**Created:** 2025-10-29
**Monorepo:** Yes (single application)

---

## Agent Lifecycle

The 6 agents operate in **phases** based on development needs:

### Phase 1: Infrastructure Setup (One-Time)

**Status:** ✅ Complete

| Agent | Folder | Responsibility | Output |
|-------|--------|-----------------|--------|
| **Infrastructure Agent** | `infrastructure/` | Configuration, logging, migrations | config/, logging/, migrations/ |
| **Ports Agent** | `ports/` | Port abstractions (contracts) | PowerReadingInputPort, models.py |
| **Adapters Agent** | `adapters/` | Adapter implementations | CSV adapter, DB adapter, etc. |

**Execution:** Run once, output stable artifacts

---

### Phase 2: Current Development (Active)

**Status:** 🚀 In Progress

| Agent | Folder | Responsibility | Output |
|-------|--------|-----------------|--------|
| **Hexagon Agent #1** | `hexagon_readings/` | Meter reading measurements | domain/, application/ |
| **Orchestrator Agent** | `orchestrator/` | Dependency wiring, examples | composition_root.py, examples/ |

**Execution:** Actively developing

---

### Phase 3: Future Development (Planned)

**Status:** ⏳ Not Started

| Agent | Folder | Responsibility | Output |
|-------|--------|-----------------|--------|
| **Hexagon Agent #2** | `hexagon_metering/` | Meter device management | domain/, application/ |

**Execution:** Starts when metering domain is ready

---

## Folder Structure & Ownership

```
src/
│
├── hexagon_readings/              ← HEXAGON AGENT #1 (Phase 2)
│   ├── domain/
│   │   ├── entities/
│   │   ├── value_objects/
│   │   ├── services/
│   │   └── exceptions/
│   ├── application/
│   │   ├── use_cases/
│   │   ├── commands/
│   │   ├── handlers/
│   │   ├── queries/
│   │   ├── dto/
│   │   ├── mappers/
│   │   └── testsourcefiles/
│   ├── USE_CASE_IMPORT_POWER_READINGS.md
│   └── HEXAGON_READINGS_ARCHITECTURE.md
│
├── hexagon_metering/              ← HEXAGON AGENT #2 (Phase 3 - Future)
│   ├── domain/
│   ├── application/
│   └── HEXAGON_METERING_ARCHITECTURE.md
│
├── ports/                         ← PORTS AGENT (Phase 1)
│   ├── models.py                  (shared domain models)
│   ├── inbound/
│   │   ├── power_reading_input_port.py
│   │   └── vi_reading_input_port.py
│   ├── outbound/
│   │   └── (repository, cache, messaging ports)
│   ├── PORTS_SPECIFICATION.md
│   └── CLAUDE.md
│
├── adapters/                      ← ADAPTERS AGENT (Phase 1)
│   ├── inbound/
│   │   ├── power_reading_csv_adapter.py
│   │   └── vi_reading_csv_adapter.py
│   ├── outbound/
│   │   ├── persistence/
│   │   ├── cache/
│   │   └── messaging/
│   ├── ADAPTER_IMPLEMENTATIONS.md
│   └── CLAUDE.md
│
├── infrastructure/                ← INFRASTRUCTURE AGENT (Phase 1)
│   ├── config/
│   │   ├── settings.py
│   │   └── .env.example
│   ├── logging/
│   │   └── setup.py
│   ├── migrations/
│   │   └── versions/
│   └── INFRASTRUCTURE_GUIDE.md
│
├── orchestrator/                  ← ORCHESTRATOR AGENT (Phase 2)
│   ├── __init__.py
│   ├── dependency_injection.py
│   ├── composition_root.py
│   ├── examples/
│   │   ├── example_import_power_readings.py
│   │   └── __init__.py
│   └── ORCHESTRATOR_GUIDE.md
│
└── README.md                      (overall architecture)
```

---

## Agent Responsibilities

### 1. Infrastructure Agent (Phase 1 - Complete)

**Owns:** `infrastructure/` package
**Status:** ✅ Setup complete, maintained long-term
**Responsibilities:**
- Environment configuration (settings.py)
- Logging setup (logging/setup.py)
- Database migrations (migrations/)
- Infrastructure utilities

**No other agent depends on decisions made by Infrastructure Agent**—it just provides utilities.

---

### 2. Ports Agent (Phase 1 - Complete)

**Owns:** `ports/` package
**Status:** ✅ Port contracts defined
**Responsibilities:**
- Define port interfaces (PowerReadingInputPort, etc.)
- Share domain models (PowerReading, VIReadings in models.py)
- Document port contracts

**Constraint:** Cannot import from adapters or hexagons

**Hexagons depend on:** Ports
**Adapters implement:** Ports

---

### 3. Adapters Agent (Phase 1 - Complete)

**Owns:** `adapters/` package
**Status:** ✅ CSV and VI adapters ready
**Responsibilities:**
- Implement all port interfaces
- Handle technology-specific code (CSV parsing, database drivers, etc.)
- Manage connections, pooling, error handling
- Convert technology errors to business exceptions

**Constraint:** Cannot modify port signatures

**Depends on:** Ports
**Depends on:** Hexagon models (for domain objects)
**Used by:** Hexagons and Orchestrator

---

### 4. Hexagon Agent #1 (Phase 2 - Active)

**Owns:** `hexagon_readings/` package
**Status:** 🚀 Active development
**Responsibilities:**
- Domain logic for meter reading measurements
- Business rules and entities
- Use cases and handlers
- DTOs and mappers
- Application orchestration

**Constraints:**
- Cannot import from adapters
- Cannot import from hexagon_metering
- Can only depend on ports

**Depends on:**
- ports.models (PowerReading)
- ports.inbound.PowerReadingInputPort
- hexagon_metering (via ports, not direct import)

**Test Files:** `hexagon_readings/application/testsourcefiles/`
**Examples:** Used by orchestrator/examples/

---

### 5. Hexagon Agent #2 (Phase 3 - Future)

**Owns:** `hexagon_metering/` package
**Status:** ⏳ Not started
**Responsibilities:**
- Domain logic for meter device management
- Meter entities, configurations, lifecycle
- Device-related use cases and handlers

**Constraints:**
- Cannot import from adapters
- Cannot import from hexagon_readings
- Can only depend on ports

**Communication with Hexagon #1:**
- Hexagon #1 calls Hexagon #2 through MeterManagementPort
- No direct imports between hexagons

---

### 6. Orchestrator Agent (Phase 2 - Active)

**Owns:** `orchestrator/` package
**Status:** 🚀 Active development
**Responsibilities:**
- Instantiate all adapters (CSV, Database, Cache, etc.)
- Inject dependencies into both hexagons
- Application bootstrap and initialization
- Dependency injection and composition
- Provide runnable examples

**Privileges:**
- **Only** agent that imports from adapters
- **Only** agent that knows about all layers
- **Only** agent that wires everything together

**Depends on:** Everything (adapters, hexagons, ports, infrastructure)

**Examples:** `orchestrator/examples/`

---

## Import Rules (Dependency Direction)

```
        orchestrator/
           ↙   ↘
    hexagon_*   adapters
       ↙          ↙
      ports ← ← ← ←
```

**Allowed imports:**

✅ hexagon_readings → ports (depends on port abstractions)
✅ hexagon_metering → ports
✅ adapters → ports (implements port contracts)
✅ adapters → hexagon_* (for domain models only, like PowerReading)
✅ orchestrator → everything (hexagons, adapters, ports, infrastructure)
✅ orchestrator → infrastructure (for config, logging)
✅ hexagon_* → infrastructure (for logging, config utilities)
✅ adapters → infrastructure (for logging, config)
✅ hexagon_metering → hexagon_readings (through ports)

**Forbidden imports:**

❌ hexagon_readings → adapters
❌ hexagon_metering → adapters
❌ hexagon_readings → hexagon_metering (only through ports)
❌ ports → adapters
❌ ports → hexagon_*
❌ adapters → ports (implements, not imports)

---

## Communication Between Hexagons

**Current (Phase 2):**
- hexagon_readings is independent
- hexagon_metering doesn't exist yet

**When Hexagon #2 is Active (Phase 3):**
- hexagon_readings calls hexagon_metering for device info
- Communication is through MeterManagementPort abstraction
- No direct imports between hexagons

**Pattern:**

```python
# In ports/outbound/
class MeterManagementPort(ABC):
    async def get_meter(self, meter_id: str) -> Meter: pass

# In hexagon_readings/application/handlers/
class ImportPowerReadingsHandler:
    def __init__(self, input_port, meter_port: MeterManagementPort):
        self.meter_port = meter_port

    async def handle(self, command):
        meter = await self.meter_port.get_meter(meter_id)  # Through port

# In orchestrator/composition_root.py
meter_service = MeterManagementService()  # From hexagon_metering
handler = ImportPowerReadingsHandler(
    input_port=csv_adapter,
    meter_port=meter_service  # Injected
)
```

---

## Development Workflow

### Phase 2 - Active Development

1. **Start Hexagon Agent #1:**
   - Develop meter reading use cases
   - Add domain logic
   - Create handlers and commands
   - Test with orchestrator examples

2. **Parallel - Orchestrator Agent:**
   - Wire adapters and hexagon #1
   - Create composition_root.py
   - Provide runnable examples
   - Handle initialization

3. **As needed - Adapters Agent:**
   - Fix or enhance adapters
   - Add new adapters (REST API, Kafka, etc.)
   - Handle new requirements

### Phase 3 - Add Hexagon #2

When meter management is needed:

1. **Start Hexagon Agent #2:**
   - Design MeterManagementPort
   - Implement metering hexagon
   - Create meter entities and use cases

2. **Update Orchestrator Agent:**
   - Instantiate hexagon_metering
   - Inject MeterManagementPort into hexagon_readings
   - Update examples

3. **No changes needed:**
   - Ports, Adapters, Infrastructure (stable)
   - hexagon_readings (unchanged, gets service via port)

---

## Testing Strategy

### Unit Tests
- Each agent tests its own code
- Agents mock dependencies (ports, other hexagons)
- No cross-agent unit tests

### Integration Tests
- Orchestrator creates full system
- Tests hexagon + adapters together
- Tests inter-hexagon communication

### Example-Driven Tests
- orchestrator/examples/ serve as acceptance tests
- Example scripts show intended usage
- Can be run to verify system works

---

## Handoff Points

### Ports Agent → Adapters Agent

**Delivers:** Port interface code
**Expects:** Adapter implementations that satisfy contracts

### Ports Agent → Hexagon Agents

**Delivers:** Port abstractions and shared models
**Expects:** Hexagon code that uses ports correctly

### Adapters Agent → Orchestrator Agent

**Delivers:** Concrete adapter implementations
**Expects:** Wiring code that instantiates and injects them

### Hexagon Agents → Orchestrator Agent

**Delivers:** Use case handlers
**Expects:** Dependency injection of adapters and cross-hexagon services

---

## Current Phase Summary

**Phase:** 2 / 3
**Active Agents:** Hexagon #1, Orchestrator
**Stable Artifacts:** Infrastructure, Ports, Adapters

### What's Done ✅
- Infrastructure setup (config, logging, migrations)
- Port contracts (PowerReadingInputPort, models)
- CSV and VI adapters
- Hexagon #1 structure (domain, application)
- Orchestrator framework (dependency injection, examples)

### What's Next 🚀
- Hexagon #1: Domain services, additional use cases
- Orchestrator: Compose hexagon #1 with adapters
- Run examples: Verify system works end-to-end

### What's Future ⏳
- Hexagon #2: Meter management domain (when needed)
- Additional adapters: REST API, Kafka, etc.
- Production deployment infrastructure

---

## Version History

**1.0 (2025-10-29):**
- Initial 6-agent architecture
- Phase 1: Infrastructure, Ports, Adapters (complete)
- Phase 2: Hexagon #1, Orchestrator (active)
- Phase 3: Hexagon #2 (planned)

---

**Maintained by:** Architecture Team
**Last Updated:** 2025-10-29
