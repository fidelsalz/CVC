# PlantUML Diagrams - Complete Index

All 15 PlantUML diagrams are now available as individual `.puml` files for easy viewing, editing, and integration.

---

## 📋 Complete Diagram List

### 1. **01_hexagonal_architecture_overview.puml**
- **Type:** Component Diagram
- **Purpose:** High-level view of entire system architecture
- **Shows:** External systems, adapters, ports, hexagon layers, infrastructure, orchestrator
- **Best for:** Understanding the big picture and architectural layers
- **Size:** 50 lines
- **Focus:** Overall system structure

---

### 2. **02_component_detailed_architecture.puml**
- **Type:** Component Diagram (Detailed)
- **Purpose:** Deep dive into component relationships and responsibilities
- **Shows:** All modules, connections, data flow, port implementations
- **Best for:** Understanding how components interact and communicate
- **Size:** 80 lines
- **Focus:** Component interactions and dependencies

---

### 3. **03_class_diagram_core_classes.puml**
- **Type:** Class Diagram
- **Purpose:** OOP structure and class contracts
- **Shows:** Classes, interfaces, attributes, methods, relationships
- **Classes:**
  - `PowerReadingInputPort` (abstract interface)
  - `PowerReadingCSVAdapter` (implements port)
  - `PowerReading` (domain model)
  - `PowerReadingDTO` (application model)
  - `ImportPowerReadingsCommand` (command object)
  - `ImportPowerReadingsResult` (result object)
  - `ImportPowerReadingsHandler` (handler/use case)
  - `PowerReadingMapper` (mapper)
  - `Settings` (configuration)
- **Best for:** Understanding code structure and class relationships
- **Size:** 70 lines
- **Focus:** Classes and their responsibilities

---

### 4. **04_sequence_diagram_execution_flow.puml**
- **Type:** Sequence Diagram
- **Purpose:** Step-by-step execution timeline showing method calls
- **Participants:**
  - User
  - Main (entry point)
  - Dependency Injection
  - PowerReadingCSVAdapter
  - ImportPowerReadingsHandler
  - PowerReadingMapper
  - Result object
- **Shows:**
  - Component creation
  - Adapter connection
  - Batch reading loop
  - Mapping and processing
  - Statistics collection
  - Adapter disconnection
- **Best for:** Debugging, understanding control flow
- **Size:** 80 lines
- **Focus:** Chronological execution order

---

### 5. **05_package_diagram_module_structure.puml**
- **Type:** Package Diagram
- **Purpose:** Directory structure and file organization
- **Shows:**
  - File locations
  - Module organization
  - Package dependencies
  - File-to-file relationships
- **Packages:**
  - orchestrator/
  - adapters/
  - ports/
  - hexagon_readings/
  - hexagon_metering/ (planned)
  - infrastructure/
- **Best for:** Navigating codebase, finding files
- **Size:** 60 lines
- **Focus:** Project structure

---

### 6. **06_deployment_diagram_runtime_view.puml**
- **Type:** Deployment Diagram
- **Purpose:** How components run in production environment
- **Nodes:**
  - Development Environment
  - Application Process
  - External Resources
- **Shows:**
  - Runtime instantiation
  - Component instances
  - File system interactions
  - Database connections (future)
- **Best for:** Deployment planning, operations understanding
- **Size:** 50 lines
- **Focus:** Runtime/deployment view

---

### 7. **07_dataflow_diagram_pipeline.puml**
- **Type:** Data Flow Diagram
- **Purpose:** How data moves through the system
- **Shows:**
  - Data sources (CSV files)
  - Processing steps (7 major steps)
  - Data transformations
  - Storage and buffering
  - Data sinks
- **Flow:**
  1. Open CSV
  2. Read Batch
  3. Parse Rows
  4. Map to DTO
  5. Process Reading
  6. Collect Stats
  7. Close CSV
- **Best for:** Understanding data pipeline and transformations
- **Size:** 35 lines
- **Focus:** Data movement and transformation

---

### 8. **08_state_diagram_adapter_lifecycle.puml**
- **Type:** State Diagram
- **Purpose:** States and transitions of the CSV adapter
- **States:**
  - **Idle:** Created but not connected
  - **Connecting:** File opening, reader initializing
  - **Connected:** File open, ready to read
  - **Reading:** Actively consuming stream
  - **StreamEnd:** All data consumed
  - **Disconnecting:** Closing file and cleanup
- **Transitions:** Triggered by `connect()`, `receive_*()`, EOF, `disconnect()`
- **Best for:** Understanding adapter behavior and lifecycle
- **Size:** 30 lines
- **Focus:** State transitions and events

---

### 9. **09_entity_diagram_data_model.puml**
- **Type:** Entity-Relationship Diagram
- **Purpose:** Data structure and relationships
- **Entities:**
  - **PowerReading** (8 attributes):
    - sr, timestamp, profile, p_imported, q_imported, p_exported, q_exported
  - **VIReadings** (9 attributes):
    - sr, timestamp, profile, v1, v2, v3, i, i1, i2, i3, fp
  - **ImportStatistics** (6 attributes):
    - id, total_readings, successful_readings, failed_readings, errors, is_success
- **Relationships:** Both reading types relate to import statistics
- **Best for:** Database design, data modeling
- **Size:** 35 lines
- **Focus:** Data model structure

---

### 10. **10_interaction_diagram_error_handling.puml**
- **Type:** Interaction Diagram
- **Purpose:** Error scenarios and recovery paths
- **Error Types:**
  - File not found
  - CSV parsing errors
  - Mapping errors
  - Validation errors
- **Shows:**
  - Error detection points
  - Error logging
  - Recovery actions
  - Graceful degradation
- **Best for:** Understanding error handling strategy
- **Size:** 60 lines
- **Focus:** Error paths and recovery

---

### 11. **11_usecase_diagram_actors_usecases.puml**
- **Type:** Use Case Diagram
- **Purpose:** Business functionality and actor interactions
- **Actors:**
  - Data Analyst
  - System Administrator
  - Automated Process
- **Use Cases:**
  - Import Power Readings from CSV
  - Import VI Readings from CSV
  - Query Power Readings (future)
  - Aggregate Readings by Time Period (future)
  - Export Data (future)
  - Configure Application (future)
  - Monitor System Health (future)
- **Relationships:** Extensions, uses, and generalization
- **Best for:** Business requirements, user interactions
- **Size:** 40 lines
- **Focus:** Business use cases

---

### 12. **12_activity_diagram_workflow.puml**
- **Type:** Activity Diagram
- **Purpose:** Business process workflow and logic flow
- **Activities:**
  - Setup (create adapters, handlers, commands)
  - Open CSV file
  - Read batches (loop)
  - Process readings (nested loop)
  - Map and validate
  - Collect statistics
  - Close file
  - Display results
  - Exit with appropriate code
- **Shows:**
  - Sequential activities
  - Decision points
  - Loops and iterations
  - Parallel processing (if applicable)
- **Best for:** Understanding business logic flow
- **Size:** 55 lines
- **Focus:** Business process steps

---

### 13. **13_timing_diagram_async_execution.puml**
- **Type:** Timing Diagram
- **Purpose:** Time-based execution and async behavior analysis
- **Shows:**
  - Component states over time
  - Async I/O operations
  - Busy/idle periods
  - Non-blocking behavior
  - Duration of operations
- **Timeline:**
  - Connect phase (~50ms)
  - Batch read and parse (~200-300ms)
  - Mapping and processing (~300ms)
  - Multiple batch iterations
  - Disconnect phase (~50ms)
- **Best for:** Performance analysis, identifying bottlenecks
- **Size:** 40 lines
- **Focus:** Timing and concurrency

---

### 14. **14_robustness_diagram_error_recovery.puml**
- **Type:** Robustness Diagram
- **Purpose:** Error handling and recovery paths
- **Objects:**
  - Boundary: CSV File (external)
  - Control: Handler (orchestration)
  - Entity: DTO (data)
  - Entity: Result (output)
- **Scenarios:**
  - Stream error → continue
  - Parse error → continue
  - Mapping error → continue
  - Processing error → continue
  - Success path → accumulate
- **Shows:**
  - Interaction flows
  - Alternative paths
  - Error handling strategies
  - Data storage
- **Best for:** Understanding error handling patterns
- **Size:** 35 lines
- **Focus:** Error recovery patterns

---

### 15. **15_matrix_diagram_traceability.puml**
- **Type:** Matrix/Traceability Diagram
- **Purpose:** Component dependencies at a glance
- **Components:**
  - example_import_power_readings
  - composition_root
  - power_reading_csv_adapter
  - import_power_readings_handler
  - power_reading_mapper
  - power_reading_input_port
  - power_reading_dto
  - power_reading_model
- **Shows:**
  - Dependency matrix
  - Traceability relationships
  - Dependency density
  - Forward/backward traceability
- **Best for:** Impact analysis, dependency review
- **Size:** 20 lines
- **Focus:** Dependency matrix visualization

---

## 🎯 How to Use These Files

### Option 1: Online Viewer
```bash
# Go to PlantUML Online Editor
https://www.plantuml.com/plantuml/uml/

# Copy content of any .puml file and paste into editor
# View and export as PNG, SVG, PDF
```

### Option 2: VS Code Extension
```bash
# Install PlantUML extension (jebbs.plantuml)
# Right-click on any .puml file
# Select "Preview Diagram"
# Or press Alt+D
```

### Option 3: Command Line (PlantUML)
```bash
# Install PlantUML first
brew install plantuml  # macOS
sudo apt-get install plantuml  # Linux

# Generate PNG
plantuml 01_hexagonal_architecture_overview.puml
# Creates: 01_hexagonal_architecture_overview.png

# Generate all diagrams
for f in *.puml; do plantuml "$f"; done
```

### Option 4: IDE Integration
- **IntelliJ IDEA/PyCharm:** Install PlantUML plugin
- **VS Code:** Install PlantUML extension
- **Sublime Text:** Install PlantUML plugin
- **Vim/Neovim:** Use vim-plantuml plugin

---

## 📊 Quick Diagram Selection

### I need to understand...

| Goal | Diagram # | File |
|------|-----------|------|
| **Overall architecture** | 1, 2 | `01_*`, `02_*` |
| **Code structure** | 3, 15 | `03_*`, `15_*` |
| **Execution flow** | 4, 12, 13 | `04_*`, `12_*`, `13_*` |
| **Data pipeline** | 7, 9 | `07_*`, `09_*` |
| **Error handling** | 10, 14 | `10_*`, `14_*` |
| **Business processes** | 11, 12 | `11_*`, `12_*` |
| **Component lifecycle** | 8 | `08_*` |
| **Deployment setup** | 6 | `06_*` |
| **Project structure** | 5 | `05_*` |
| **Performance/timing** | 13 | `13_*` |

---

## 🔄 Common Workflows

### Onboard New Team Member
**Read in order:** 1 → 5 → 2 → 3
- Understand architecture
- Understand file structure
- Understand components
- Understand classes

### Debug a Bug
**Read in order:** 4 → 10 → 3
- Understand what happened (flow)
- Understand error handling
- Understand code structure

### Add a New Feature
**Read in order:** 1 → 11 → 5 → 3 → 12
- Understand extension points
- Understand related use cases
- Find where to add code
- Understand classes to modify
- Understand workflow

### Optimize Performance
**Read in order:** 13 → 7 → 2 → 4
- Find bottlenecks (timing)
- Understand data pipeline
- Identify optimization points
- Understand exact flow

### Write Tests
**Read in order:** 3 → 10 → 4
- Understand what to test
- Understand error scenarios
- Understand test cases

---

## 🎨 File Naming Convention

Each file follows this pattern:
```
NN_description_of_diagram.puml
```

Where:
- `NN` = Sequential number (01-15)
- `description` = Hyphen-separated lowercase description
- `.puml` = PlantUML file extension

### Examples:
- `01_hexagonal_architecture_overview.puml`
- `04_sequence_diagram_execution_flow.puml`
- `10_interaction_diagram_error_handling.puml`

---

## 📁 File Organization

```
orchestrator/examples/
├── 01_hexagonal_architecture_overview.puml
├── 02_component_detailed_architecture.puml
├── 03_class_diagram_core_classes.puml
├── 04_sequence_diagram_execution_flow.puml
├── 05_package_diagram_module_structure.puml
├── 06_deployment_diagram_runtime_view.puml
├── 07_dataflow_diagram_pipeline.puml
├── 08_state_diagram_adapter_lifecycle.puml
├── 09_entity_diagram_data_model.puml
├── 10_interaction_diagram_error_handling.puml
├── 11_usecase_diagram_actors_usecases.puml
├── 12_activity_diagram_workflow.puml
├── 13_timing_diagram_async_execution.puml
├── 14_robustness_diagram_error_recovery.puml
├── 15_matrix_diagram_traceability.puml
├── README_PUML_DIAGRAMS.md (this file)
├── ARCHITECTURE_DIAGRAMS.md (consolidated version)
├── APPLICATION_TRACE.md (detailed trace)
├── DIAGRAMS_QUICK_REFERENCE.md (quick guide)
└── example_import_power_readings.py (example script)
```

---

## 🚀 Suggested Usage Patterns

### For Documentation
```markdown
# System Architecture

## Overview
![Hexagonal Architecture](01_hexagonal_architecture_overview.puml)

## Components
![Component Details](02_component_detailed_architecture.puml)

## Execution Flow
![Sequence Diagram](04_sequence_diagram_execution_flow.puml)
```

### For Pull Requests
Include relevant diagrams when:
- Adding new components (reference #2, #5)
- Changing execution flow (reference #4, #12)
- Modifying error handling (reference #10, #14)
- Adding classes (reference #3)

### For Code Reviews
- Use class diagram (#3) to discuss OOP design
- Use sequence diagram (#4) to trace logic
- Use error handling (#10, #14) to review error paths

### For Performance Reviews
- Use timing diagram (#13) to identify bottlenecks
- Use data flow (#7) to optimize pipeline

---

## 📖 Related Documentation

| Document | Purpose |
|----------|---------|
| `ARCHITECTURE_DIAGRAMS.md` | All 15 diagrams in one file (markdown version) |
| `APPLICATION_TRACE.md` | Detailed execution trace and explanation |
| `DIAGRAMS_QUICK_REFERENCE.md` | Quick reference and viewer options |
| `example_import_power_readings.py` | Runnable example code |

---

## 💡 Tips for Editing

### Adding to a Diagram
1. Open `.puml` file in your editor
2. Add new component/class/state following existing format
3. Save file
4. Regenerate image (PlantUML tool will do this)

### Common PlantUML Elements
```plantuml
' Components
component "Name" as alias

' Classes
class ClassName {
    +attribute: type
    +method(): return_type
}

' Relationships
Class1 --> Class2 : relationship
Interface <|-- Implementation : implements

' States
State1 --> State2 : trigger_event
```

### Best Practices
- Keep file sizes reasonable (< 100 lines)
- Use descriptive labels
- Maintain consistent naming
- Comment complex relationships
- Use colors for clarity

---

## 🔗 PlantUML Resources

- **Official Website:** https://plantuml.com/
- **Online Editor:** https://www.plantuml.com/plantuml/uml/
- **Documentation:** https://plantuml.com/guide
- **Examples:** https://plantuml.com/examples
- **CheatSheet:** https://real-world-plantuml.com/

---

## 📞 Support

For questions about:
- **Architecture:** See `APPLICATION_TRACE.md`
- **Diagram Details:** See `DIAGRAMS_QUICK_REFERENCE.md`
- **Code Examples:** See `example_import_power_readings.py`
- **Setup/Usage:** See README_PUML_DIAGRAMS.md (this file)

---

## 📊 Statistics

| Metric | Value |
|--------|-------|
| Total Diagrams | 15 |
| Total Lines of Code | ~850 |
| Diagram Types | 11 |
| Components Shown | 40+ |
| Relationships Shown | 60+ |
| Files in Examples Directory | 19 |

