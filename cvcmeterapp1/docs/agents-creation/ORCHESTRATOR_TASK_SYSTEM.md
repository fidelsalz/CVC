# Orchestrator Task System

## Overview

Orchestrator coordinates code creation across agents using a file-based task system. Each agent monitors their task directory and updates status as work progresses.

---

## Directory Structure

```
backend/src/
├── tasks/
│   ├── PHASE_1_PORTS_PENDING.md          ← Orchestrator assigns, portsagent reads
│   ├── PHASE_1_PORTS_IN_PROGRESS.md      ← portsagent updates during work
│   ├── PHASE_1_PORTS_COMPLETE.md         ← portsagent marks when done
│   │
│   ├── PHASE_2_ADAPTERS_PENDING.md       ← Orchestrator assigns (after phase 1)
│   ├── PHASE_2_ADAPTERS_IN_PROGRESS.md
│   ├── PHASE_2_ADAPTERS_COMPLETE.md
│   │
│   ├── PHASE_3_HEXAGON_PENDING.md        ← Orchestrator assigns (after phase 2)
│   ├── PHASE_3_HEXAGON_IN_PROGRESS.md
│   ├── PHASE_3_HEXAGON_COMPLETE.md
│   │
│   ├── PHASE_4_INFRA_PENDING.md          ← Orchestrator assigns (after phase 3)
│   ├── PHASE_4_INFRA_IN_PROGRESS.md
│   ├── PHASE_4_INFRA_COMPLETE.md
│   │
│   ├── PHASE_5_ORCHESTRATE_PENDING.md    ← Orchestrator assigns (after phase 4)
│   ├── PHASE_5_ORCHESTRATE_IN_PROGRESS.md
│   ├── PHASE_5_ORCHESTRATE_COMPLETE.md
│   │
│   └── ARCHIVE/
│       ├── PHASE_1_PORTS_COMPLETE_20251030.md
│       └── ... (historical records)
```

---

## Task File Format

All task files follow this markdown structure:

```markdown
# PHASE X: [Agent Task Name]

**Phase:** [1-5]
**Agent:** [agent name]
**Assigned:** [date]
**Status:** pending|in_progress|complete
**Due:** [estimated date]

## Overview
[What needs to be created]

## Task Details

### 1. Create Port Interfaces (if Phase 1)
- Location: `ports/inbound/` or `ports/outbound/`
- Files:
  - [ ] power_reading_input_port.py
  - [ ] models.py (update with new models)
- Requirements:
  - Define async methods
  - Add docstrings
  - Document in PORTS_SPECIFICATION.md

### 2. Create Adapters (if Phase 2)
- Location: `adapters/inbound/` or `adapters/outbound/`
- Files:
  - [ ] power_reading_csv_adapter.py
- Requirements:
  - Implement port interfaces
  - Import only from ports/
  - Handle errors gracefully

### 3. Create Domain Logic (if Phase 3)
- Location: `hexagon_readings/domain/` or `hexagon_readings/application/`
- Files:
  - [ ] handlers/import_handler.py
  - [ ] dto/power_reading_dto.py
- Requirements:
  - Use port abstractions
  - No imports from adapters
  - Include domain logic

### 4. Setup Infrastructure (if Phase 4)
- Location: `infrastructure/`
- Files:
  - [ ] config/settings.py updates
  - [ ] migrations/ (if needed)
- Requirements:
  - Support other agents' needs
  - Document configuration

### 5. Wire Components (if Phase 5)
- Location: `orchestrator/`
- Files:
  - [ ] composition_root.py (update)
  - [ ] examples/example_[feature].py
- Requirements:
  - Inject all dependencies
  - Create runnable example
  - Verify end-to-end

## Dependency Constraints

### Allowed Imports
- portsagent: Only ports/
- adaptersagent: ports/, infrastructure/
- hexagonagent1: ports/, infrastructure/, own domain/
- hexagonagent2: ports/, infrastructure/, own domain/
- infraagent: Only infrastructure/
- orchestrator: Everything (adapters/, hexagons/, ports/, infrastructure/)

### Forbidden Imports
- ❌ hexagon → adapters
- ❌ adapters → hexagon
- ❌ ports → adapters
- ❌ ports → hexagon
- ❌ hexagon_readings → hexagon_metering (only through ports)

## Acceptance Criteria

- [ ] All files created at correct paths
- [ ] Code follows architecture rules
- [ ] No forbidden imports
- [ ] Docstrings complete
- [ ] Tests pass (if applicable)
- [ ] Documentation updated
- [ ] Ready for next phase

## Notes

[Space for implementation notes, issues, questions]

---

## Status History

| Status | Timestamp | Notes |
|--------|-----------|-------|
| pending | [date] | Created by orchestrator |
| in_progress | [date] | Agent started work |
| complete | [date] | Agent completed task |

---

**Orchestrator Contact:** orchestrator (orchestrator@local)
**Agent Assigned:** [agent name]
```

---

## Agent Workflow

### portsagent Example

```bash
# 1. Monitor for new tasks
watch 'ls -lh tasks/PHASE_1_PORTS_*.md'

# 2. Read task when assigned
cat tasks/PHASE_1_PORTS_PENDING.md

# 3. Update status to in_progress
sed -i 's/Status: pending/Status: in_progress/' tasks/PHASE_1_PORTS_PENDING.md
mv tasks/PHASE_1_PORTS_PENDING.md tasks/PHASE_1_PORTS_IN_PROGRESS.md

# 4. Create required files
mkdir -p ports/inbound
touch ports/inbound/power_reading_input_port.py
# ... implement code ...

# 5. Mark complete
mv tasks/PHASE_1_PORTS_IN_PROGRESS.md tasks/PHASE_1_PORTS_COMPLETE.md

# 6. Wait for orchestrator to verify and assign next phase
```

---

## Orchestrator Workflow

### Phase-by-Phase Coordination

```bash
# 1. Assign Phase 1 to portsagent
echo "Status: pending" > tasks/PHASE_1_PORTS_PENDING.md

# 2. Wait for completion (orchestrator checks)
while [ ! -f "tasks/PHASE_1_PORTS_COMPLETE.md" ]; do
    echo "Waiting for portsagent..."
    sleep 10
done

# 3. Validate Phase 1 (check no forbidden imports, etc)
# If valid, proceed to Phase 2

# 4. Assign Phase 2 to adaptersagent
echo "Status: pending" > tasks/PHASE_2_ADAPTERS_PENDING.md

# 5. Wait and validate...
# Repeat for all phases
```

---

## Quick Reference: Task Assignments

| Phase | Agent | Task | Duration |
|-------|-------|------|----------|
| 1 | portsagent | Define port interfaces + models | ~1 hour |
| 2 | adaptersagent | Implement adapters + error handling | ~2 hours |
| 3 | hexagonagent1 | Domain entities + use cases + handlers | ~3 hours |
| 4 | infraagent | Config + logging + migrations | ~1 hour |
| 5 | orchestrator | Wire composition + examples | ~1 hour |

---

## Status Checks

```bash
# Check all phases
for phase in {1..5}; do
    echo "=== Phase $phase ==="
    if [ -f "tasks/PHASE_${phase}_*_PENDING.md" ]; then
        echo "Status: PENDING (not assigned yet)"
    elif [ -f "tasks/PHASE_${phase}_*_IN_PROGRESS.md" ]; then
        echo "Status: IN PROGRESS"
    elif [ -f "tasks/PHASE_${phase}_*_COMPLETE.md" ]; then
        echo "Status: COMPLETE ✅"
    fi
done
```

---

## Integration with Claude Sessions

When orchestrator Claude session needs to assign work:

```markdown
# Step 1: Create task file
cat > tasks/PHASE_1_PORTS_PENDING.md << 'EOF'
# PHASE 1: Define Port Interfaces

**Agent:** portsagent
**Status:** pending
**Assigned:** 2025-10-30

## Task
Create PowerReadingInputPort interface and domain models

## Files to Create
- [ ] ports/inbound/power_reading_input_port.py
- [ ] Update ports/models.py

## Details
Define async import_readings() method...
EOF

# Step 2: Notify portsagent
echo "New task assigned: PHASE_1_PORTS_PENDING.md"
echo "portsagent, please read and begin work"

# Step 3: Wait for completion
# portsagent updates: PHASE_1_PORTS_PENDING.md → PHASE_1_PORTS_COMPLETE.md

# Step 4: Verify and proceed
cat tasks/PHASE_1_PORTS_COMPLETE.md
# Check code quality, no violations, etc.
# Create next task
```

---

## Troubleshooting

### Agent Stuck on Task
```bash
# Check task status
cat tasks/PHASE_X_AGENT_IN_PROGRESS.md

# Ask agent for update
# If too long, escalate to orchestrator
```

### Task Forgotten
```bash
# Orchestrator reassigns if agent doesn't update
# Remove abandoned task
rm tasks/PHASE_X_AGENT_IN_PROGRESS.md

# Re-create as pending
cat > tasks/PHASE_X_AGENT_PENDING.md << EOF
# PHASE X: [Re-assigned Task]
...
EOF
```

### Validation Failed
```bash
# Task moved back to IN_PROGRESS for fixes
mv tasks/PHASE_X_AGENT_COMPLETE.md tasks/PHASE_X_AGENT_IN_PROGRESS.md

# Agent fixes issues and updates again
```

---

## Archive Old Tasks

```bash
# Move completed tasks to archive
mkdir -p tasks/ARCHIVE
mv tasks/PHASE_*_COMPLETE.md tasks/ARCHIVE/PHASE_*_COMPLETE_$(date +%Y%m%d).md

# Keep history but reduce clutter
```

---

## Summary

**Orchestrator's Role:**
1. Create task file in `tasks/PHASE_X_*_PENDING.md`
2. Agent reads, works, creates `tasks/PHASE_X_*_COMPLETE.md`
3. Orchestrator validates completion
4. Orchestrator creates next phase task
5. Repeat until all 5 phases done

**Communication:** File-based, simple, no external tools needed

**Status Tracking:** File names indicate status (PENDING → IN_PROGRESS → COMPLETE)

**Dependencies Enforced:** Task descriptions include allowed imports
