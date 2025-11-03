# PlantUML Diagrams - Quick Reference & Visualization Guide

## How to View These Diagrams

### Option 1: Online PlantUML Viewer
1. Go to: https://www.plantuml.com/plantuml/uml/
2. Copy the PlantUML code from `ARCHITECTURE_DIAGRAMS.md`
3. Paste into the text area
4. View and export

### Option 2: VS Code Extension
1. Install: `PlantUML` extension (jebbs.plantuml)
2. Open `ARCHITECTURE_DIAGRAMS.md`
3. Right-click on diagram → "Preview Current Diagram"
4. Or use shortcut: `Alt+D`

### Option 3: Command Line
```bash
# Install PlantUML
brew install plantuml  # macOS
sudo apt-get install plantuml  # Linux
choco install plantuml  # Windows

# Generate PNG from diagram
plantuml ARCHITECTURE_DIAGRAMS.md -o ./diagrams/
```

### Option 4: IDE Integration
- **IntelliJ IDEA**: Install PlantUML plugin
- **PyCharm**: Install PlantUML Integration plugin
- **VS Code**: Use "PlantUML Previewer" extension

---

## 15 Diagrams Summary

### 1. **Hexagonal Architecture Overview** 🏗️
**Type:** Component Diagram
**Purpose:** High-level view of entire system
**Shows:**
- External systems (CSV, REST, Kafka)
- Adapters implementing ports
- Ports as boundaries
- Hexagon (business logic)
- Infrastructure layer
- Orchestrator

**Best for:** Understanding the big picture

---

### 2. **Detailed Component Architecture** 📦
**Type:** Component Diagram
**Purpose:** Deep dive into component relationships
**Shows:**
- All modules and their connections
- Data flow between components
- Port implementations
- Adapter responsibilities
- Infrastructure dependencies

**Best for:** Understanding how components interact

---

### 3. **Core Classes & Relationships** 🏛️
**Type:** Class Diagram
**Purpose:** OOP structure and class contracts
**Shows:**
- PowerReadingCSVAdapter class
- PowerReadingInputPort interface
- ImportPowerReadingsHandler class
- PowerReading domain model
- PowerReadingDTO application model
- ImportPowerReadingsCommand
- ImportPowerReadingsResult
- PowerReadingMapper
- Relationships (inheritance, composition, dependency)

**Best for:** Understanding code structure and contracts

---

### 4. **Execution Flow** ▶️
**Type:** Sequence Diagram
**Purpose:** Step-by-step execution timeline
**Shows:**
- Chronological order of operations
- Method calls between components
- Data passed between objects
- Batch processing loop
- Error handling
- Activation bars showing time spent in each component

**Best for:** Debugging and understanding flow

---

### 5. **Package/Module Structure** 📂
**Type:** Package Diagram
**Purpose:** Directory structure and file organization
**Shows:**
- All source files organized by package
- Dependencies between packages
- File-to-file relationships
- Documentation files

**Best for:** Navigating codebase and finding files

---

### 6. **Deployment/Runtime View** 🚀
**Type:** Deployment Diagram
**Purpose:** How components run in production
**Shows:**
- Application process
- Component instances at runtime
- File system interactions
- Database connections (future)
- Node boundaries

**Best for:** Deployment planning and operations

---

### 7. **Data Flow** 🌊
**Type:** Data Flow Diagram
**Purpose:** How data moves through system
**Shows:**
- Data sources (CSV files)
- Processing steps
- Transformations
- Storage
- Sinks
- Data stores

**Best for:** Understanding data pipeline

---

### 8. **Adapter Lifecycle** 🔄
**Type:** State Diagram
**Purpose:** States and transitions of adapter
**Shows:**
- Idle state (before connection)
- Connecting state
- Connected state
- Reading state
- Stream end state
- Disconnecting state
- State transitions and events

**Best for:** Understanding adapter behavior

---

### 9. **Data Model** 💾
**Type:** Entity-Relationship Diagram
**Purpose:** Data structure and relationships
**Shows:**
- PowerReading entity
- VIReadings entity
- ImportStatistics entity
- Relationships between entities
- Primary keys
- Attributes

**Best for:** Database design and data modeling

---

### 10. **Error Handling Flow** ⚠️
**Type:** Interaction Diagram
**Purpose:** Error scenarios and recovery
**Shows:**
- Error types and sources
- Error propagation
- Error handling points
- Recovery actions
- Logging
- Graceful degradation

**Best for:** Understanding error handling strategy

---

### 11. **Use Cases** 👥
**Type:** Use Case Diagram
**Purpose:** Business functionality and actors
**Shows:**
- System actors (analyst, admin, automation)
- Use cases (import, query, aggregate, export)
- Actor relationships to use cases
- Use case dependencies

**Best for:** Business requirements and user interactions

---

### 12. **Business Process** 🔁
**Type:** Activity Diagram
**Purpose:** Business process flow
**Shows:**
- Sequential activities
- Decision points
- Parallel processing
- Loop structures
- Start and end points

**Best for:** Understanding business logic flow

---

### 13. **Timing/Performance** ⏱️
**Type:** Timing Diagram
**Purpose:** Time-based execution view
**Shows:**
- Component states over time
- Async I/O operations
- Duration of operations
- Busy/idle periods
- Non-blocking behavior

**Best for:** Performance analysis and optimization

---

### 14. **Robustness** 🛡️
**Type:** Robustness Diagram
**Purpose:** Error handling and recovery paths
**Shows:**
- Boundary objects (interfaces)
- Control objects (handlers)
- Entity objects (data)
- Interaction flows
- Alternative flows for errors

**Best for:** Understanding error paths

---

### 15. **Component Traceability Matrix** 📊
**Type:** Matrix Diagram
**Purpose:** Component dependencies at a glance
**Shows:**
- All components in rows and columns
- Dependencies marked with arrows
- Traceability relationships
- Dependency density

**Best for:** Impact analysis and dependency review

---

## 📋 Diagram Selection Guide

### I want to understand...

| Goal | Diagram | Why |
|------|---------|-----|
| Overall architecture | 1, 2, 5 | Shows structure and relationships |
| Code structure | 3, 15 | Shows classes and dependencies |
| How it executes | 4, 12, 13 | Shows flow and timing |
| Data pipeline | 7, 9 | Shows data movement |
| Error handling | 10, 14 | Shows error paths |
| Business processes | 11, 12 | Shows use cases and workflows |
| Component lifecycle | 8 | Shows state transitions |
| For deployment | 6 | Shows runtime setup |
| Component interactions | 2, 4 | Shows how components talk |
| Performance | 13 | Shows timing and concurrency |

---

## 🎯 Common Tasks & Diagrams

### Task: Onboard New Team Member
**Read diagrams:** 1 → 5 → 2 → 3
1. Hexagonal overview (understand architecture)
2. Package structure (understand files)
3. Components (understand modules)
4. Classes (understand code)

### Task: Fix a Bug
**Read diagrams:** 4 → 10 → 3
1. Execution flow (understand what happened)
2. Error handling (understand how error was handled)
3. Classes (understand the code)

### Task: Add New Feature
**Read diagrams:** 1 → 11 → 5 → 3 → 12
1. Architecture (understand extension points)
2. Use cases (understand new use case)
3. Files (understand where to add code)
4. Classes (understand what to modify)
5. Activity (understand implementation flow)

### Task: Optimize Performance
**Read diagrams:** 13 → 7 → 2 → 4
1. Timing (find bottlenecks)
2. Data flow (understand data pipeline)
3. Components (identify optimization points)
4. Sequence (understand exact flow)

### Task: Write Tests
**Read diagrams:** 3 → 10 → 4
1. Classes (understand what to test)
2. Error handling (understand error scenarios)
3. Sequence (understand test cases)

---

## 🔍 Diagram Details

### Diagram 1: Hexagonal Architecture Overview
```
Key elements:
- External Systems (top)
- Adapters (middle-left)
- Ports (middle-center) [Boundary]
- Hexagon: hexagon_readings (middle-right)
- Infrastructure (bottom-left)
- Orchestrator (bottom-right)

Read pattern:
Left to right = External to internal
Top to bottom = Inbound to outbound
```

### Diagram 4: Sequence Diagram
```
Key elements:
- Participants (top): User, Main, DI, Adapter, Handler, Mapper, Result
- Timeline (vertical axis): Top to bottom = chronological order
- Arrows: Method calls and returns
- Activation boxes: Time spent in component

Patterns:
- Thin arrow → = call
- Dashed arrow ← = return
- Box around participant = active
```

### Diagram 8: Adapter Lifecycle
```
States:
┌─────────────────────────────────────┐
│         Idle                        │
│  (created, not connected)           │
└──────────────┬──────────────────────┘
               │ connect()
┌──────────────▼──────────────────────┐
│      Connecting                     │
│  (opening file, initializing)       │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│      Connected                      │
│  (file open, ready to read)         │
└──────────────┬──────────────────────┘
               │ receive_reading()
               │ receive_batch()
┌──────────────▼──────────────────────┐
│      Reading                        │
│  (actively consuming stream)        │
└──────────────┬──────────────────────┘
               │ EOF reached
┌──────────────▼──────────────────────┐
│      StreamEnd                      │
│  (all data consumed)                │
└──────────────┬──────────────────────┘
```

### Diagram 12: Activity Diagram
```
Shapes:
• Oval = Start/End
◇ Diamond = Decision
□ Rectangle = Activity
─→ Arrow = Control flow
┤├ Fork/Join = Parallel

Flow:
Start → Setup → Loop (decision points) → Close → End
```

---

## 🎨 Diagram Styles

All diagrams use:
- **Theme:** plain (clean, minimal)
- **Background:** light gray (#F5F5F5)
- **Colors:** Standard PlantUML (blue, green, red)

### Customization
Want to modify? Edit the `@startuml` blocks:

```plantuml
@startuml my_diagram
!theme plain
skinparam backgroundColor #F5F5F5
skinparam classBorderColor #333333
skinparam classBackgroundColor #FFFFFF

' Your diagram here

@enduml
```

---

## 🔗 Relationships Between Diagrams

```
              ┌─────────────────────┐
              │ Hexagonal Overview  │
              │   (Diagram 1)       │
              └──────────┬──────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
    ┌────▼────┐      ┌───▼──┐      ┌───▼────┐
    │Components│      │Package│      │Deployment│
    │  (2)     │      │  (5)  │      │  (6)   │
    └────┬─────┘      └───┬──┘      └────┬───┘
         │                │               │
    ┌────▼─────┐      ┌───▼──┐      ┌────▼───┐
    │Classes    │      │Sequence│     │Data    │
    │  (3)      │      │  (4)   │      │Model  │
    └───────────┘      └────┬──┘      │  (9)  │
                            │         └───────┘
                       ┌────▼───────┐
                       │Error       │
                       │Handling(10)│
                       └────────────┘
```

---

## 💡 Tips & Best Practices

### Reading Class Diagrams
- Solid arrow = inheritance (↑ = child to parent)
- Dotted arrow = implementation (realizes interface)
- Solid line = composition/association
- Multiplicity = cardinality (0..1, 1..*, etc.)

### Reading Sequence Diagrams
- Time flows downward
- Read left to right for messages
- Activation box = component is active
- Loss = message dropped
- Self-call = recursion

### Reading State Diagrams
- Circles = states
- Arrows = transitions
- Labels = events/conditions
- [Guard] = condition
- / action = side effect

### Common Patterns
- **Factory Pattern**: Class creates instances
- **Repository Pattern**: DAO or adapter for persistence
- **Dependency Injection**: Constructor injection of interfaces
- **Strategy Pattern**: Different implementations of interface
- **Observer Pattern**: Listeners and events

---

## 🚀 Next Steps

1. **View the diagrams** using your preferred tool
2. **Map to code** - Open source code alongside diagrams
3. **Add more** - Create new diagrams as code evolves
4. **Document changes** - Update diagrams when architecture changes
5. **Use in PRs** - Include diagrams in pull request descriptions

---

## 📚 References

### PlantUML Resources
- Official Docs: https://plantuml.com/
- Real-world Examples: https://github.com/plantuml-examples
- Cheat Sheet: https://plantuml.com/guide

### Hexagonal Architecture
- Original Paper: https://alistair.cockburn.us/hexagonal-architecture/
- Blog Post: https://medium.com/@edamtoft/hexagonal-architecture-explained-2adad64ff127
- Python Examples: https://github.com/cosmicpython/code

### Python Patterns
- Design Patterns: https://refactoring.guru/design-patterns/python
- Architecture Patterns: https://www.cosmicpython.com/

---

## 📞 Questions?

- **Need clarification?** Check the APPLICATION_TRACE.md
- **Want to extend?** See section 15 in APPLICATION_TRACE.md
- **Performance questions?** Check Diagram 13 and section 14.2 in APPLICATION_TRACE.md
- **Testing questions?** See section 9 in APPLICATION_TRACE.md

