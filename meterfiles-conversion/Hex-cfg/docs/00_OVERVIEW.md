# Hex-cfg Project Documentation - Complete Overview

**Project:** CFG File Parser for Hexing HXF300 Electrical Meters
**Status:** ✓ Core extraction working, batch processing enabled, optimized for TimescaleDB
**Last Updated:** 2025-11-03

---

## Quick Start

### Goal
Extract electrical meter data from `.cfg` files (JSON format containing DLMS/COSEM encoded data)

### Primary Use Case: Load Profiles with Scaling
**Extract time-series data (15-minute intervals) with proper units, optimized for TimescaleDB**

#### Single CFG File
```bash
python scripts/extract_profiles.py test/test1.cfg
# Creates: test/output/27872306_profile_1.csv, test/output/27872306_profile_2.csv
```

#### Directory of CFG Files (Batch Processing)
```bash
python scripts/extract_profiles.py /path/to/cfg/directory/
# Lists all *.cfg files and asks for confirmation
# Creates: /path/to/cfg/directory/output/[meter_id]_profile_*.csv
```

#### Custom Output Directory
```bash
python scripts/extract_profiles.py /path/to/directory/ --output-dir /custom/output/
# Processes all files, outputs to custom location
```

**CSV Format:** Optimized for TimescaleDB
- Columns: `Meter_ID, Timestamp, [Measurements...], Profile`
- Filename: `{METER_ID}_profile_{PROFILE_NUM}.csv`
- Single timestamp column (no redundant date/time splits)

### Secondary Use Case: Raw Data Inspection
**Extract all data points with raw values (no scaling)**

```bash
python scripts/extract_rawprofiles.py test/test1.cfg
# Outputs: All profiles with generic Value_*_Raw headers (suffixed `_raw.csv`)
```

**Use:** When debugging, understanding structure, or inspecting raw values

---

## Project Structure

```
├── docs/                          # Documentation (THIS FOLDER)
│   ├── 00_OVERVIEW.md            # You are here
│   ├── SCRIPT_DOCUMENTATION.md   # Load profile scripts & gaps
│   ├── README.md                 # Core modules documentation
│   ├── DELIVERY_SUMMARY.md       # Component inventory (older work)
│   └── WORKFLOW_COMBINED.md      # System architecture (older work)
│
├── src/                           # Core Python modules
│   ├── dlms_decoder.py           # DLMS/COSEM type parser
│   ├── dlms_address_mapper.py    # Maps DLMS addresses to measurements
│   ├── cfg_parser.py             # CFG JSON parser (legacy)
│   ├── scale_factors.py          # Scale factor management (legacy)
│   ├── models.py                 # Data classes (legacy)
│   ├── timestamp_parser.py       # DLMS timestamp parsing (legacy)
│   ├── validator.py              # Excel validation (legacy)
│   └── __init__.py
│
├── scripts/                       # Executable scripts
│   ├── extract_profiles.py       # ⭐ MAIN: Extract profiles with scaling
│   ├── extract_rawprofiles.py    # Extract all profiles (raw)
│   ├── parse_and_validate.py     # Legacy: CFG + Excel validation
│   ├── debug_capture_objects.py  # Debug: Analyze Capture Objects
│   ├── debug_buffer.py           # Debug: Analyze buffer structure
│   ├── parse_cfg.py              # Debug: Parse CFG structure
│   ├── simple_debug.py           # Debug: Basic pattern analysis
│   ├── validate_results.py       # Debug: Compare with reference
│   └── __init__.py
│
├── test/                          # Test data & reference files
│   ├── test1.cfg                 # Test meter #1 configuration
│   ├── test2.cfg                 # Test meter #2 configuration
│   └── models/                   # Reference output files
│       ├── test2-profile1.csv    # Expected output for test2, profile 1
│       └── test2-profile2.csv    # Expected output for test2, profile 2
│
├── output/                        # Generated output files
│   ├── {METER_ID}_profile_1.csv  # Scaled profile 1
│   ├── {METER_ID}_profile_2.csv  # Scaled profile 2
│   ├── {METER_ID}_profile_*_raw.csv  # Raw profiles (from extract_rawprofiles.py)
│   └── (other debug outputs)
│
└── README.md                      # Project root readme
```

---

## System Components

### ✅ Working & Current

#### `extract_profiles.py` (PRIMARY - MAIN SCRIPT)
- **What:** Extracts 2 load profiles per device with scaled values
- **Input:** Single CFG file OR directory of CFG files
- **Output:** CSV files optimized for TimescaleDB with format `{METER_ID}_profile_{N}.csv`
- **Status:** ✓ Functional, batch processing enabled, values match reference data
- **Features:**
  - ✓ Single file processing (backward compatible)
  - ✓ **Batch directory processing** with user confirmation (NEW)
  - ✓ Smart output paths (creates `output/` in input location if not specified)
  - ✓ Meter ID as first column
  - ✓ Single Timestamp column (TimescaleDB optimized)
  - ✓ Proper scaling applied (Raw 2267 → Scaled 226.7V)
- **Example Commands:**
  ```bash
  # Single file
  python scripts/extract_profiles.py test/test1.cfg

  # Batch process directory
  python scripts/extract_profiles.py /path/to/cfgs/

  # Custom output
  python scripts/extract_profiles.py /cfgs/ --output-dir /results/
  ```

#### `extract_rawprofiles.py` (REFERENCE)
- **What:** Extracts all profiles with raw unscaled values
- **Input:** Same CFG files
- **Output:** All profiles (typically 4) with generic headers
- **Status:** ✓ Functional, shows raw extracted values
- **Use:** Debugging, understanding data structure

#### `dlms_decoder.py`
- **What:** Parses DLMS/COSEM data types (09, 06, 12, 0A)
- **Status:** ✓ Stable, tested
- **Used by:** Both extraction scripts

#### `dlms_address_mapper.py`
- **What:** Maps DLMS hex addresses to measurement names and scales
- **Status:** ⚠️ **CRITICAL GAP** - Scales are hardcoded, see below

### ⚠️ Legacy (May Work, Not Primary Use)

- `cfg_parser.py` - Alternative CFG parsing approach
- `scale_factors.py` - Scale management (not used in extract_profiles.py)
- `models.py` - Data classes for legacy system
- `timestamp_parser.py` - Legacy timestamp handling
- `validator.py` - Excel reference validation (legacy)
- `parse_and_validate.py` - Combined parser + validator script

---

## Critical Gap: Scale Factors

### The Problem
**Scale factors in `dlms_address_mapper.py` are currently hardcoded:**
```python
'0100201900FF': ('V-L1', 0.1, ''),          # Voltage scale = 0.1
'01001F1900FF': ('I-L1', 0.001, ''),        # Current scale = 0.001
'0100011900FF': ('Imported Active Power', 0.0001, 'kw')  # Power scale = 0.0001
```

### How Scales Were Determined
By reverse-engineering from reference model files:
- Raw 2267 → Expected 226.7V → Scale = 0.1
- Raw 78 → Expected 0.078A → Scale = 0.001
- Raw 169 → Expected 0.0169kW → Scale = 0.0001

### Why This Is A Problem
1. ❌ **Not generalizable** - Different meter types may have different scales
2. ❌ **Not self-documenting** - Scales don't explain where they came from
3. ❌ **Unknown addresses default to 1.0** - May be completely wrong
4. ❌ **Not discoverable from CFG** - Scales might be stored in CFG but we haven't found them

### Where Scales SHOULD Be Stored
Investigate these locations in the CFG JSON:

1. **FF01** items - Profile descriptor/metadata
2. **FF04** items - Capture period or timing info
3. **FF05** items - Additional profile metadata
4. **Attribute descriptors** - Hidden in DataItem structures
5. **Unit/scale definitions** - In address-related items
6. **DLMS Standard classes** - Class 0x03, 0x04 (registers) may have scale attributes

See `SCRIPT_DOCUMENTATION.md` for detailed investigation guidance.

---

## Output Formats

### extract_profiles.py Output
```
Timestamp,Date,time,Imported Active Power (kw),Imported Reactive Power (kvar),Exported Active Power (kw),Exported Reactive Power (kvar),Profile
2025-08-03 00:00:00,2025-08-03,00:00:00,0.0169,0.0076,0.0000,0.0000,1
```

### extract_rawprofiles.py Output
```
Timestamp,Date,Time,Value_1_Raw,Value_2_Raw,Value_3_Raw,Value_4_Raw,Profile
2025-08-03T00:00:00,2025-08-03,00:00:00,169,76,0,0,1
```

---

## File Cross-Reference

| Document | Describes | Current Status | Read When |
|----------|-----------|-----------------|-----------|
| **SCRIPT_DOCUMENTATION.md** | extract_profiles.py, extract_rawprofiles.py, scale factor gap | ✓ Current | Implementing or debugging extraction |
| **README.md** | Core modules (dlms_decoder.py, etc.) | ⚠️ Partly outdated | Understanding module APIs |
| **DELIVERY_SUMMARY.md** | Component inventory (old work) | ⚠️ Legacy | Historical reference |
| **WORKFLOW_COMBINED.md** | System architecture (old work) | ⚠️ Legacy | Understanding legacy system |
| **REVISAR-COMPLETE_PROJECT_STATUS.md** | Previous status notes | ⚠️ Legacy | Historical reference |

---

## How to Use This Documentation

### I want to...

**Extract load profiles with proper scaling:**
→ Use `extract_profiles.py` and read `SCRIPT_DOCUMENTATION.md`

**Understand the DLMS decoder:**
→ Read `README.md` section on `dlms_decoder.py`

**Debug extraction issues:**
→ Use debug scripts in `/scripts/debug_*.py`

**Understand module APIs:**
→ Check `README.md` for individual module documentation

**Find where scale factors come from:**
→ Read "Critical Gap: Scale Factors" above and `SCRIPT_DOCUMENTATION.md`

---

## Current Test Results

### Test 1 (test1.cfg)
- ✓ Profile 1: 1,896 records, 2 measurements (power)
- ✓ Profile 2: 1,896 records, 9 measurements (voltage, current, power factor)

### Test 2 (test2.cfg)
- ✓ Profile 1: 5,823 records, 4 measurements (power) - **VALUES MATCH REFERENCE**
- ✓ Profile 2: 5,823 records, 9 measurements (voltage, current) - **VALUES MATCH REFERENCE**

---

## Next Work

### Immediate
1. ✓ ~~Implement load profile extraction~~ **DONE**
2. ✓ ~~Apply scale factors~~ **DONE**
3. ✓ ~~Match reference model output~~ **DONE**

### Next Phase
1. **Investigate scale factor storage in CFG**
2. **Extract scales dynamically instead of hardcoding**
3. **Add unit tests for scale discovery**
4. **Validate with multiple meter types**

### For Next Agent
See `SCRIPT_DOCUMENTATION.md` section "Next Steps for Next Agent"
