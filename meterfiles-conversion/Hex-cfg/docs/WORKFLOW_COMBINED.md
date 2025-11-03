# System Architecture (Legacy Phase)

**Version:** 1.0
**Date:** 2025-10-24
**Status:** ✓ Complete (Historical)
**Note:** This document describes the initial architecture. Current workflow focuses on load profile extraction. See `00_OVERVIEW.md` for current approach.

---

## Overview

This document describes the complete workflow of the CFG parser application, showing how components interact, how data flows through the system, and the clear separation between production and testing code.

---

## Key Principle: Decoupled Architecture

### ✓ Core Parser (Production)
- **Completely independent**
- **NO external dependencies** (except Python stdlib)
- **Pure parsing logic**
- **Can parse .cfg files standalone**
- **Ready for FastAPI integration**

### ✓ Validator (Testing Only)
- **Completely optional**
- **Separate module**
- **Only depends on openpyxl (Excel library)**
- **Never required for production use**
- **Can be imported/used independently**

### ✓ Data Models (Central)
- **Serializable to JSON**
- **FastAPI/Pydantic ready**
- **No database dependencies**
- **Can be used with any output format**

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                   CFG Parser Application                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │   PRODUCTION (Required)                              │  │
│  │  ┌──────────┐  ┌────────────┐  ┌──────────────────┐ │  │
│  │  │ CFGParser│─→│DLMSDecoder │  │ScaleFactorMgr    │ │  │
│  │  └──────────┘  └────────────┘  └──────────────────┘ │  │
│  │       │             │                   │             │  │
│  │       └─────────────┼───────────────────┘             │  │
│  │                     ↓                                 │  │
│  │            ┌─────────────────┐                        │  │
│  │            │  Models/Output  │                        │  │
│  │            │ MeasurementSet  │                        │  │
│  │            └─────────────────┘                        │  │
│  │                     ↓                                 │  │
│  │            CSV / JSON / Database                      │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │   TESTING (Optional - Not in production)             │  │
│  │            ┌──────────────────┐                       │  │
│  │  Excel ───→│  CFGValidator    │                       │  │
│  │            └──────────────────┘                       │  │
│  │                     ↓                                 │  │
│  │            ValidationReport                          │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Production Workflow

### Scenario: FastAPI Application Processing Meter File

```
1. USER UPLOADS CFG FILE
   └─ Via HTTP endpoint
      └─ File saved temporarily

2. APPLICATION INVOKES PARSER
   └─ CFGParser.parse_file(cfg_path)
      └─ Execution time: 200-300ms

3. PARSER PROCESSES FILE
   Step 3a: Load JSON
   Step 3b: Extract device info
   Step 3c: For each of 34 templates:
            For each of 209 items:
               - Decode DLMS value (types 09, 06, 12, 0A)
               - Apply scale factor
               - Create Measurement object
   Step 3d: Create MeasurementSet

4. APPLICATION RETURNS RESULT
   └─ Serialize to JSON
      └─ Return via FastAPI endpoint
      └─ Client receives structured data

5. OPTIONAL: EXPORT DATA
   └─ Save to CSV
      └─ Store in database
      └─ Archive in file system
```

**Key Point:** No Excel file involved. Pure parsing.

---

## Testing Workflow

### Scenario: QA Testing New Parser Version

```
1. TEST SCRIPT LAUNCHES
   └─ parse_and_validate.py
      └─ Auto-detects CFG and Excel files

2. SCRIPT PARSES CFG
   └─ Uses CFGParser (same as production)
      └─ Gets MeasurementSet

3. SCRIPT LOADS EXCEL REFERENCE
   └─ Imports CFGValidator
      └─ Loads .xlsx file
      └─ Extracts expected values

4. SCRIPT COMPARES VALUES
   └─ For each measurement:
      - Get parsed value
      - Get expected value from Excel
      - Calculate difference
      - Determine if match
   └─ Track match percentage

5. SCRIPT GENERATES REPORT
   └─ ValidationReport object
      └─ Save to JSON
      └─ Print to console
      └─ Calculate statistics

6. RESULTS DISPLAYED
   └─ "Match Rate: 100%"
      └─ Validation status: PASSED
```

**Key Point:** Excel only used for testing. Completely optional.

---

## Component Interactions

### CFGParser

**Role:** Orchestrator, main entry point

**Dependencies:**
- `DLMSDecoder` (for value decoding)
- `ScaleFactorManager` (for scaling)
- `TimestampParser` (for dates)
- `Models` (for data structures)

**Does NOT depend on:**
- ✗ Validator
- ✗ Excel/openpyxl
- ✗ Any external service

**Public Method:**
```python
parse_file(cfg_file_path: str) -> MeasurementSet
```

---

### DLMSDecoder

**Role:** DLMS/COSEM data type decoder

**Supports:**
- Type 09: Octet String
- Type 06: Double-long unsigned
- Type 12: Long unsigned
- Type 0A: Long octet string

**Is standalone utility:**
- Can be used independently
- No side effects
- Fully testable

**Public Method:**
```python
decode(hex_value: str) -> Any  # int or str
```

---

### ScaleFactorManager

**Role:** Scale factor application and management

**Features:**
- Loads configuration (JSON)
- 7 scale factor types
- Auto-detection from field names
- Decimal precision handling

**Is standalone utility:**
- Can be used independently
- Configuration-driven
- Extensible

**Public Methods:**
```python
apply_scale(raw_value: int, measurement_type: str) -> float
get_unit(measurement_type: str) -> str
detect_measurement_type(field_name: str) -> str
```

---

### CFGValidator

**Role:** Validation against reference data (TEST ONLY)

**Dependencies:**
- `openpyxl` (for Excel reading)
- Input: `MeasurementSet` + `.xlsx` file

**Does NOT depend on:**
- CFGParser (can validate any data)
- ScaleFactorManager
- DLMSDecoder

**Is completely optional:**
- Can be excluded from production build
- Only imported in test script
- Never required for parsing

**Public Methods:**
```python
validate_measurement_set(
    measurement_set: MeasurementSet,
    xlsx_path: str
) -> ValidationReport
```

---

### Models

**Role:** Data containers, serialization

**Contains:**
- `Measurement`: Single reading
- `MeasurementSet`: Complete extraction result
- `ValidationResult`: Single comparison
- `ValidationReport`: Validation results
- Enums: `MeasurementType`, `Phase`

**All classes:**
- Have `to_dict()` and `to_json()` methods
- FastAPI/Pydantic compatible
- Serializable without external libs

---

## Data Flow Diagram

### Production Path (No Excel)
```
CFG File
   ↓
[CFGParser.parse_file]
   ├─ Load JSON
   ├─ Extract device info
   └─ For each item:
       ├─ [DLMSDecoder.decode] → raw value
       ├─ [ScaleFactorManager.apply_scale] → scaled value
       └─ [Models.Measurement] → create object
   ↓
[MeasurementSet]
   ├─ measurements: List[Measurement]
   ├─ device_info: DeviceInfo
   └─ templates: List[TemplateInfo]
   ↓
[Output Formats]
   ├─ CSV export
   ├─ JSON export
   └─ Database insert
```

### Testing Path (With Excel)
```
CFG File                    Excel File
   ├─────────────┬──────────────┤
   ↓             ↓
[CFGParser]     [CFGValidator]
   ↓                ↓
MeasurementSet     Load reference
   └────────┬───────┘
            ↓
       [Compare]
            ↓
    [ValidationReport]
            ↓
         JSON file
         + Console output
```

---

## Dependency Matrix

| Module | CFGParser | Decoder | Scaler | Timer | Validator | Excel |
|--------|-----------|---------|--------|-------|-----------|-------|
| CFGParser | - | ✓ | ✓ | ✓ | - | - |
| DLMSDecoder | - | - | - | - | - | - |
| ScaleFactorManager | - | - | - | - | - | - |
| TimestampParser | - | - | - | - | - | - |
| CFGValidator | - | - | - | - | - | ✓ |
| Models | ✓ | ✓ | ✓ | ✓ | ✓ | - |

**Key:**
- ✓ = Depends on
- `-` = No dependency

**Observations:**
- Core modules have minimal dependencies
- Only Validator depends on external lib (openpyxl)
- Validator does NOT depend on parser
- Circular dependencies: NONE
- Can exclude validator from production

---

## Deployment Scenarios

### Scenario 1: Production API Server

**Include:**
- ✓ CFGParser
- ✓ DLMSDecoder
- ✓ ScaleFactorManager
- ✓ TimestampParser
- ✓ Models
- ✓ JSON/CSV export

**Exclude:**
- ✗ CFGValidator
- ✗ openpyxl library

**Dependencies:**
- Python 3.8+
- Standard library only

**Endpoint:**
```python
@app.post("/parse")
async def parse_meter(file: UploadFile) -> MeasurementSet:
    parser = CFGParser()
    return parser.parse_file(file.path)
```

---

### Scenario 2: Development/Testing

**Include:**
- ✓ All production modules
- ✓ CFGValidator
- ✓ Test scripts
- ✓ openpyxl library

**Use:**
- `parse_and_validate.py` for QA
- Unit tests for validation
- Integration tests with Excel

**Dependencies:**
- Python 3.8+
- openpyxl >= 3.10.0
- pytest >= 7.0.0

---

### Scenario 3: Batch Processing

**Include:**
- ✓ Core parser modules
- ✓ Database adapter

**Process:**
```python
files = glob.glob("meters/*.cfg")
for file in files:
    parser = CFGParser()
    result = parser.parse_file(file)
    db.insert_measurements(result)
```

**No Excel involved in batch.**

---

## Configuration

### Scale Factors Configuration

**File:** `PHASE1_MAPPING_CONFIG.json`

**Structure:**
```json
{
    "scale_factors": {
        "ENERGY": {
            "unit": "kWh",
            "scale": 0.001
        },
        "VOLTAGE": {
            "unit": "V",
            "scale": 0.1
        }
        ...
    }
}
```

**Used by:**
- ScaleFactorManager (production)
- Validator (testing)

**Impact:**
- Extensible for different meter types
- No code changes needed to adjust scales
- Configuration-driven behavior

---

## Error Handling

### Production Path

**Errors are tracked but non-fatal:**

```python
try:
    result = parser.parse_file("meter.cfg")
    # Errors during parsing are logged
    # But parsing continues
    print(f"Errors: {result.error_count}")
except CFGParseError as e:
    # File-level errors (JSON, missing file, etc.)
    # Return error response
    raise HTTPException(status_code=400, detail=str(e))
```

**Measurement-level errors:**
- Logged in MeasurementSet.error_count
- Item is skipped
- Parsing continues for other items
- Final result includes items successfully parsed

---

### Testing Path

**Validation errors:**

```python
try:
    report = validator.validate_measurement_set(
        measurement_set,
        "ref.xlsx"
    )
except ValidatorError as e:
    # File/Excel errors
    print(f"Validation error: {e}")
```

**Comparison errors:**
- Caught and logged
- Individual mismatches tracked
- Report generated with all results
- Match percentage calculated

---

## Testing Strategy

### Unit Tests

**File:** `tests/test_dlms_decoder.py`

**Scope:** DLMSDecoder only

**Test Types:**
1. **Correct decoding** - All 4 types
2. **Known values** - Phase 1 samples
3. **Edge cases** - Empty, max values, zero
4. **Error conditions** - Invalid hex, unknown types

**Run:**
```bash
pytest tests/test_dlms_decoder.py -v
```

---

### Integration Test

**File:** `scripts/parse_and_validate.py`

**Scope:** Complete pipeline

**Test Steps:**
1. Parse CFG file
2. Load Excel reference
3. Compare measurements
4. Generate report
5. Export CSV

**Run:**
```bash
python scripts/parse_and_validate.py
```

---

### Validation

**What is tested:**
- Device identification
- Energy measurements
- Voltage readings
- Current measurements
- Scale factor application
- Timestamp extraction

**Tolerance:** 0.001 (configurable)

**Report includes:**
- Match count and percentage
- Failed comparisons
- Status (PASSED, FAILED, PARTIAL)

---

## Performance Characteristics

### Single File Parsing (27872306 meter)

| Operation | Time | Notes |
|-----------|------|-------|
| JSON Load | 20ms | File I/O |
| Parse All Items | 150ms | DLMS decode + scale |
| Create Output | 30ms | Object creation |
| **Total Parse** | **200ms** | |
| **Excel Validation** | **600ms** | Includes file load |
| **Total Pipeline** | **800ms** | Parse + validate |

### Scalability

- **Linear with item count** - 209 items → 150ms
- **Per-item cost** - ~0.7ms per item
- **Batch processing** - Can process 100+ files/minute
- **Memory** - <50MB per file

---

## Future Extensions

### Phase 2B: Elster Format Support
```
.msr file → [ElsterParser] → MeasurementSet
(Same models, different decoder)
```

### Phase 3: FastAPI Integration
```python
@app.post("/api/v1/parse")
async def parse_file(file: UploadFile) -> MeasurementSet:
    parser = CFGParser()
    return parser.parse_file(file)

@app.post("/api/v1/validate")
async def validate_file(
    parsed: MeasurementSet,
    reference: UploadFile
) -> ValidationReport:
    validator = CFGValidator()
    return validator.validate_measurement_set(parsed, reference)
```

### Phase 4: Database Integration
```python
@app.post("/api/v1/parse-and-store")
async def parse_and_store(file: UploadFile) -> dict:
    parser = CFGParser()
    result = parser.parse_file(file)
    db.insert_measurement_set(result)
    return {"status": "stored", "count": len(result.measurements)}
```

---

## Summary

### ✓ Decoupling Benefits
1. **Production code is clean** - No test dependencies
2. **Testing is optional** - Can be excluded from deployment
3. **Flexible deployment** - Use only what you need
4. **Easy to extend** - Add validators, parsers, exporters
5. **Testable in isolation** - Each module can be tested alone

### ✓ Key Strengths
- **No external dependencies in production**
- **Excel only used for testing**
- **CFG parsing is standalone**
- **Validator is completely optional**
- **Clear data flow**
- **Serializable output**

### ✓ Ready For
- Production deployment
- FastAPI integration
- Multiple meter formats
- Batch processing
- Database storage

---

**Document Status:** ✓ Complete
**Workflow Status:** ✓ Implemented
**Ready for:** Phase 3 (FastAPI) or Phase 2B (Elster Format)
