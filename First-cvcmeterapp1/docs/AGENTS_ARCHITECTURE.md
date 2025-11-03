# Hexagonal Architecture Agents System

## Overview

The cvcmeterapp1 project employs a multi-agent system that enforces hexagonal (ports & adapters) architecture through filesystem-level permissions and role-based access control. Each agent is a specialized AI coding assistant responsible for a specific architectural layer. An orchestrator agent coordinates between them, ensuring architectural integrity and contract compliance.

---

## The Three Core Agents

### 1. **HexagonAgent** (The Domain Architect)
**Responsibility:** Domain & Application Layer

**Scope of Control:**
- `backend/src/domain/` - Full read/write/execute
- `backend/src/application/` - Full read/write/execute

**Permissions:** `rwx` (Full)

**Core Responsibilities:**
- Define and maintain domain entities, value objects, and domain logic
- Implement domain services and business rules
- Create use cases, commands, and queries in the application layer
- Establish domain exceptions and validation rules
- Design DTOs and mappers for application layer
- **Cannot:** Modify ports or adapters directly

**Key Constraints:**
- Must not be aware of specific implementations
- All external dependencies are described through ports
- Works in isolation from infrastructure details
- Focuses purely on "what the system does" not "how it does it"

**Interaction Pattern:**
- Defines business rules that ports must support
- Specifies contracts through port interfaces
- Awaits implementation from adaptersagent

---

### 2. **PortsAgent** (The Contract Architect)
**Responsibility:** Port Definitions & Interface Contracts

**Scope of Control:**
- `backend/src/ports/` - Full read/write/execute
- `backend/src/domain/` - Read-only access
- `backend/src/application/` - Read-only access
- `backend/src/adapters/` - Read-only access

**Permissions:**
- `rwx` on ports/
- `rx` on domain/, application/, adapters/

**Core Responsibilities:**
- Define inbound ports (interfaces for services hexagonagent creates)
- Define outbound ports (interfaces that adaptersagent must implement)
- Ensure contracts are stable and well-documented
- Validate that ports properly abstract domain/application from infrastructure
- Review and approve port modifications
- Bridge understanding between domain requirements and technical implementations
- **Cannot:** Implement the ports or modify domain/application

**Key Constraints:**
- Ports must be abstract and implementation-agnostic
- Must understand both domain requirements and adapter constraints
- Changes to ports require coordination with both other agents
- Acts as a "contract arbiter"

**Interaction Pattern:**
- Reads requirements from hexagonagent's domain/application
- Translates them into clean port interfaces
- Provides specifications that adaptersagent must implement
- Ensures both sides comply with contracts

---

### 3. **AdaptersAgent** (The Infrastructure Engineer)
**Responsibility:** Adapter Implementations & External Integrations

**Scope of Control:**
- `backend/src/adapters/` - Full read/write/execute
- `backend/src/domain/` - Read-only access
- `backend/src/application/` - Read-only access
- `backend/src/ports/` - Read-only access

**Permissions:**
- `rwx` on adapters/
- `rx` on domain/, application/, ports/

**Core Responsibilities:**
- Implement inbound adapters (API endpoints, CLI commands)
- Implement outbound adapters (database, cache, external services)
- Handle all infrastructure-specific concerns (ORMs, HTTP clients, etc.)
- Manage persistence layer implementations (PostgreSQL, TimescaleDB)
- Implement event publishing and messaging
- Configure caching strategies
- **Cannot:** Modify domain/application logic or port definitions

**Key Constraints:**
- Must implement exactly what ports specify, no more, no less
- Cannot access domain business logic directly (only through ports)
- Cannot modify contracts (ports)
- All adapter code must be interchangeable through port interfaces
- Must be technology-agnostic to business logic

**Interaction Pattern:**
- Reads port specifications from portsagent
- Reads business requirements from domain/application (read-only)
- Implements concrete adapters that satisfy port contracts
- Never violates port boundaries
- Can be replaced or refactored without affecting domain/application

---

## Communication Flow

```
hexagonagent (Domain/Application)
        ↓ specifies requirements
    portsagent (Ports/Contracts)
        ↓ translates to contracts
    adaptersagent (Implementations)
        ↓ implements to spec

All communication flows through READ-ONLY port contracts
No direct agent-to-agent code sharing outside of ports
```

---

## Orchestrator Agent Responsibilities

The orchestrator agent sits above these three and ensures:

### 1. **Architectural Integrity**
- Verify that domain/application never directly imports from adapters
- Ensure ports are the only connection between hexagon and adapters
- Monitor for violations of the architecture pattern

### 2. **Coordination**
- Route requirements from hexagonagent through portsagent to adaptersagent
- Manage feedback loops when contracts need adjustment
- Ensure changes to one layer don't break others

### 3. **Contract Validation**
- Verify adaptersagent implementations satisfy port contracts
- Check that hexagonagent uses only port-defined interfaces
- Ensure portsagent maintains clear, stable contracts

### 4. **Conflict Resolution**
- If hexagonagent needs a new capability: evaluate if it's a domain concern
- If portsagent identifies conflicting requirements: resolve with both agents
- If adaptersagent can't implement a port: escalate to portsagent/hexagonagent

### 5. **Testing & Validation**
- Unit tests: hexagonagent tests domain/application
- Adapter tests: adaptersagent tests adapter implementations
- Integration tests: verify port contracts work end-to-end
- E2E tests: validate system behavior

---

## Operational Guidelines for Orchestrator

### When Adding a Feature:
1. **Start with hexagonagent:** Define domain entities and use cases
2. **Move to portsagent:** Translate to port interfaces
3. **End with adaptersagent:** Implement concrete adapters
4. **Verify:** Test contract compliance and integration

### When Fixing Bugs:
1. Identify which layer contains the bug
2. Route fix request to appropriate agent
3. Verify fix doesn't violate architecture boundaries
4. Re-validate integration between agents

### When Refactoring:
1. **Domain refactoring:** Only hexagonagent touches domain/application
2. **Contract refactoring:** Coordinate with all three agents
3. **Adapter refactoring:** Only adaptersagent, may not change ports

### When Conflicts Arise:
- **"We need to access domain logic from an adapter"** → Architecture violation. Rethink design.
- **"Port contract is unclear"** → portsagent reviews and clarifies
- **"Adapter can't implement port spec"** → Port may be unrealistic; portsagent coordinates with hexagonagent
- **"Domain needs adapter-specific behavior"** → Domain concern crossed the boundary; redesign needed

---

## Benefits of This Architecture

✅ **Separation of Concerns:** Each agent focuses on one architectural layer
✅ **Contract-First Design:** Contracts are king; implementations follow
✅ **Testability:** Each layer can be tested independently
✅ **Replaceability:** Adapters can be swapped without touching domain
✅ **Scalability:** New adapters, new technologies don't affect core logic
✅ **Enforcement:** Filesystem permissions make architecture violations impossible
✅ **Clarity:** Agent permissions make responsibilities crystal clear

---

## Technology Stack Per Agent

### HexagonAgent Stack:
- Python (domain entities, business logic)
- Pydantic (validation, value objects)
- Pure Python (no framework dependencies in domain)

### PortsAgent Stack:
- Python ABC (Abstract Base Classes) for port definitions
- Protocol (typing.Protocol) for structural typing
- Clear interface documentation

### AdaptersAgent Stack:
- FastAPI (inbound API adapter)
- SQLAlchemy (PostgreSQL/TimescaleDB persistence)
- Redis client (caching)
- Message brokers (event publishing)
- Any technology needed to satisfy ports

---

## File Structure Alignment

```
backend/src/
├── domain/                    # HexagonAgent ONLY
│   ├── entities/
│   ├── value_objects/
│   ├── exceptions/
│   └── services/
├── application/               # HexagonAgent ONLY
│   ├── use_cases/
│   ├── dto/
│   └── mappers/
├── ports/                     # PortsAgent ONLY
│   ├── inbound/
│   └── outbound/
└── adapters/                  # AdaptersAgent ONLY
    ├── inbound/
    └── outbound/
```

---

## Success Metrics

1. **No circular dependencies** - Adapters never import from domain/application
2. **Contract coverage** - 100% of ports have concrete implementations
3. **Isolation** - Each agent can work independently without blocking others
4. **Test coverage** - Unit + integration tests verify contracts
5. **Documentation** - Ports are clearly documented for all agents
