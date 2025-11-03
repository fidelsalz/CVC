# Orchestrator: Code Creation Coordination Guide

## Purpose
The orchestrator agent coordinates code creation across all agents to ensure architecture compliance and dependency ordering.

---

## Code Creation Workflow

### Phase 1: Contracts First (Ports Agent)
**Agent:** portsagent
**Responsibility:** Define all port interfaces and shared models
**Orchestrator action:** Request port definitions

**Example request to portsagent:**
```
Define these port interfaces in ports/:
1. PowerReadingInputPort (inbound)
   - Methods: async import_readings()
   - Returns: PowerReading

2. MeterRepositoryPort (outbound)
   - Methods: async save_meter()
   - Returns: Meter

3. Shared models in ports/models.py
   - PowerReading, Meter, VIReading classes
```

**Orchestrator validates:** All ports created → proceed to Phase 2

---

### Phase 2: Implementations (Adapters Agent)
**Agent:** adaptersagent
**Responsibility:** Implement all port interfaces
**Orchestrator action:** Request adapter implementations

**Example request to adaptersagent:**
```
Implement these adapters in adapters/:

1. PowerReadingCSVAdapter (adapters/inbound/)
   - Implements: PowerReadingInputPort
   - Reads from: CSV files
   - Uses: ports.models.PowerReading

2. MeterRepositoryAdapter (adapters/outbound/persistence/)
   - Implements: MeterRepositoryPort
   - Reads from: ports/
   - Writes to: database
```

**Orchestrator validates:**
- Each adapter imports only from ports/
- All port interfaces implemented
- No cross-adapter imports
- Proceed to Phase 3

---

### Phase 3: Domain Logic (Hexagon Agents)
**Agent:** hexagonagent1, hexagonagent2 (future)
**Responsibility:** Implement domain logic using ports
**Orchestrator action:** Request domain and application code

**Example request to hexagonagent1:**
```
Create hexagon_readings domain and application:

1. Domain (hexagon_readings/domain/):
   - Entities: MeterReading, ReadingValue
   - Services: ReadingValidator, ReadingProcessor
   - Exceptions: InvalidReadingError, DuplicateReadingError
   - Only imports from: domain/, ports/models

2. Application (hexagon_readings/application/):
   - Commands: ImportPowerReadingsCommand
   - Handlers: ImportPowerReadingsHandler
     * Depends on: PowerReadingInputPort (from ports/)
     * Returns: PowerReadingDTO
   - DTOs: PowerReadingDTO, ReadingResponseDTO
   - Mappers: PowerReadingMapper
   - Only imports from: domain/, ports/, application/
```

**Orchestrator validates:**
- Domain has NO imports from adapters
- Application uses only port abstractions
- No hexagon-to-hexagon direct imports
- Proceed to Phase 4

---

### Phase 4: Infrastructure Setup (Infrastructure Agent)
**Agent:** infraagent
**Responsibility:** Configuration, logging, migrations
**Orchestrator action:** Request infrastructure components

**Example request to infraagent:**
```
Create infrastructure/:

1. Config (infrastructure/config/):
   - settings.py: Database URL, port configs
   - .env.example: Environment variables template

2. Logging (infrastructure/logging/):
   - setup.py: Logger configuration
   - Log level: DEBUG, INFO, WARNING, ERROR

3. Migrations (infrastructure/migrations/):
   - Database schema for: meters, readings, vi_readings
```

**Orchestrator validates:**
- All configs imported by other agents
- No circular dependencies
- Database migrations align with domain models
- Proceed to Phase 5

---

### Phase 5: Composition & Wiring (Orchestrator)
**Agent:** orchestrator
**Responsibility:** Wire everything together
**Orchestrator action:** Create composition root

**Example composition_root.py:**
```python
# orchestrator/composition_root.py

from adapters.inbound.power_reading_csv_adapter import PowerReadingCSVAdapter
from hexagon_readings.application.handlers import ImportPowerReadingsHandler
from infrastructure.config import settings
from infrastructure.logging import setup_logger

class CompositionRoot:
    def __init__(self):
        # Initialize all adapters
        self.csv_adapter = PowerReadingCSVAdapter()

        # Initialize hexagons with injected ports
        self.import_handler = ImportPowerReadingsHandler(
            input_port=self.csv_adapter
        )

    async def run_example(self):
        # Run orchestrated example
        await self.import_handler.handle(...)
```

**Orchestrator validates:**
- All dependencies injected correctly
- Example runs end-to-end
- No import violations
- Ready for testing

---

## Dependency Order

```
Phase 1: ports/
    ↓
Phase 2: adapters/ (implements ports/)
    ↓
Phase 3: hexagon_readings/, hexagon_metering/ (use ports/)
    ↓
Phase 4: infrastructure/ (used by all)
    ↓
Phase 5: orchestrator/ (wires everything)
    ↓
Testing & Examples
```

---

## Orchestrator Code Creation Checklist

### For Each New Feature:

**1. Ports Agent (Define Contracts)**
- [ ] Define input port(s) in `ports/inbound/`
- [ ] Define output port(s) in `ports/outbound/`
- [ ] Add shared models to `ports/models.py`
- [ ] Document port contracts in `ports/PORTS_SPECIFICATION.md`

**2. Adapters Agent (Implement Contracts)**
- [ ] Implement input adapters in `adapters/inbound/`
- [ ] Implement output adapters in `adapters/outbound/`
- [ ] Add error handling and validation
- [ ] Document in `adapters/ADAPTER_IMPLEMENTATIONS.md`

**3. Hexagon Agent #1 (Domain Logic)**
- [ ] Create domain entities in `hexagon_readings/domain/entities/`
- [ ] Create value objects in `hexagon_readings/domain/value_objects/`
- [ ] Create domain services in `hexagon_readings/domain/services/`
- [ ] Create use case handlers in `hexagon_readings/application/handlers/`
- [ ] Create DTOs in `hexagon_readings/application/dto/`
- [ ] Create mappers in `hexagon_readings/application/mappers/`

**4. Infrastructure Agent (Setup)**
- [ ] Update config if needed
- [ ] Create migrations if needed
- [ ] Update logging setup if needed

**5. Orchestrator Agent (Wire & Test)**
- [ ] Add to `composition_root.py`
- [ ] Create example in `orchestrator/examples/`
- [ ] Run and verify end-to-end

---

## Communication Between Orchestrator & Agents

### Orchestrator Request Format

**File:** `orchestrator/TASK_REQUEST_{agent}_{date}.md`

```markdown
# Task Request for [AGENT]
**Date:** 2025-10-30
**Status:** In Progress

## Task
[What to create]

## Ports/Interfaces Used
[What ports/interfaces to use]

## Files to Create
- file1.py
- file2.py

## Implementation Notes
[Any specific requirements]

## Validation Criteria
- [ ] No imports from forbidden packages
- [ ] All tests pass
- [ ] Documentation complete
```

### Agent Response Format

**File:** `[agent_folder]/COMPLETION_REPORT.md`

```markdown
# Completion Report
**Date:** 2025-10-30
**Status:** Complete

## Created Files
- [file1.py](path/to/file1.py)
- [file2.py](path/to/file2.py)

## Implementation Summary
[What was done]

## Validation Results
- All tests: ✅
- Import compliance: ✅
- Documentation: ✅

## Ready for Next Phase
Yes ✅
```

---

## Validation Rules (Orchestrator Enforces)

### Ports Agent ✅
- Can only create in `ports/` folder
- No imports from adapters or hexagons
- All interfaces documented

### Adapters Agent ✅
- Can only create in `adapters/` folder
- Must import from `ports/`
- Can import domain models from hexagons (read-only)
- No imports from orchestrator

### Hexagon Agents ✅
- Can only create in `hexagon_*/` folder
- Must import from `ports/`
- Cannot import from `adapters/`
- Cannot import between hexagons directly

### Infrastructure Agent ✅
- Can only create in `infrastructure/` folder
- Used by all agents but no agent-specific code

### Orchestrator ✅
- Can create in `orchestrator/` folder
- Only place that imports from adapters
- Wires everything together
- Cannot create domain logic

---

## Example: Add New Use Case

**Step 1: Orchestrator requests port from portsagent**
```markdown
# Task: Add MeterManagementPort

Create ports/outbound/meter_management_port.py:
- Interface with methods: get_meter(), list_meters(), update_meter()
```

**Step 2: Orchestrator requests adapter from adaptersagent**
```markdown
# Task: Implement MeterManagementAdapter

Create adapters/outbound/meter_management_adapter.py:
- Implements MeterManagementPort
- Uses database for persistence
```

**Step 3: Orchestrator requests feature from hexagonagent1**
```markdown
# Task: Add GetMeterUseCase

Create hexagon_readings/application/handlers/get_meter_handler.py:
- Depends on MeterManagementPort (from ports/)
- Uses MeterRepository via port injection
```

**Step 4: Orchestrator updates composition_root**
```python
# Wire the new handler
meter_adapter = MeterManagementAdapter()
get_meter_handler = GetMeterHandler(
    meter_port=meter_adapter
)
```

**Step 5: Orchestrator validates**
- Ports created → ✅
- Adapters implement ports → ✅
- Hexagon uses only ports → ✅
- Composition wires correctly → ✅

---

## Tools & Scripts for Orchestrator

```bash
# Validate all imports
find . -name "*.py" -exec grep -l "from adapters" hexagon_readings/ hexagon_metering/ ports/ 2>/dev/null

# Check folder permissions for each agent
getfacl hexagon_readings/ | grep hexagonagent1
getfacl ports/ | grep portsagent
getfacl adapters/ | grep adaptersagent

# Verify composition root is complete
grep "class CompositionRoot" orchestrator/composition_root.py
```

---

## Summary

**Orchestrator's Role in Code Creation:**

1. **Plan** - Request features in order (ports → adapters → hexagons → infra → wire)
2. **Coordinate** - Track which agent creates what
3. **Validate** - Ensure no architecture violations
4. **Integrate** - Wire all pieces in composition root
5. **Test** - Create examples that use full system

**Each agent creates code in their folder, orchestrator ensures it all fits together.**
