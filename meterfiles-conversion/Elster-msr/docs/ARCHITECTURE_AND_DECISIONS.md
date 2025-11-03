# MSR Processor - Architecture & Design Decisions

**Document Purpose:** Explain WHY certain technical choices were made, for future maintainers

---

## Architecture Overview

```
Input (MSR Files)
        ↓
┌───────────────────────────────────────────┐
│ extract_header_info()                     │
│ - Get Meter ID                            │
│ - Get Reading ID (8 digits)               │
│ - Get Timestamp (ddmmyyhhhmmss)           │
└───────────────────────────────────────────┘
        ↓
┌───────────────────────────────────────────┐
│ parse_timestamp()                         │
│ - Convert ddmmyyhhhmmss → datetime object │
│ - Enable proper date/time arithmetic      │
└───────────────────────────────────────────┘
        ↓
┌───────────────────────────────────────────┐
│ extract_profile_data()                    │
│ - Read records starting at 0x70b8         │
│ - Parse 21 parameters per record          │
│ - Apply scale factors                     │
│ - Validate ranges                         │
└───────────────────────────────────────────┘
        ↓
┌───────────────────────────────────────────┐
│ generate_readings_csv() or                │
│ generate_metadata_csv() or both           │
│ - Format data for CSV export              │
│ - Add date/time columns                   │
│ - Handle missing values                   │
└───────────────────────────────────────────┘
        ↓
Output (CSV Files)
```

---

## Data Flow

### Input: MSR Binary File

```
File: A3R_1234567890_20241101142626.msr (115,712 bytes)

Structure:
├── Bytes 0x000-0x120: ASCII Header
│   └── Contains: Meter ID, Reading ID, Timestamp
├── Bytes 0x120-0x7000: Binary Metadata
│   └── Contains: Parameter definitions, config
├── Bytes 0x70B8-0x1C300: Profile Data Section
│   ├── Record 0 (183 bytes)
│   │   ├── Param1: Voltage_L1 (4 bytes: U16)
│   │   ├── Param2: Voltage_L2 (4 bytes: U16)
│   │   ...
│   │   ├── Param21: Phase_Angle_L3_L1 (4 bytes: U16)
│   │   └── Metadata (63 bytes)
│   ├── Record 1 (183 bytes)
│   └── ... repeats ~474 times
└── Bytes 0x1C300+: Footer

Total Records: ~474 per file (15-min intervals over ~5 days)
```

### Processing: Parameter Extraction

```
Record Byte 0-1 (Voltage_L1)
    ↓
struct.unpack('>H', bytes[0:2])  → 6154 (raw integer)
    ↓
6154 * 0.01 (scale factor)       → 61.54 V
    ↓
Validate: 0 < 61.54 < 300?       → YES, keep
    ↓
Store: record['Voltage_L1_V'] = 61.54
```

### Output: CSV Files

**Type 1 (Readings):** Simple 4-column output
```
Meter_ID | Date | Time | Active_Power_L1
```

**Type 2 (Metadata):** Full 24-column output
```
Meter_ID | Date | Time | Voltage_L1 | Voltage_L2 | ... | Phase_Angle_L3_L1
```

---

## Design Decisions & Rationale

### Decision 1: Use Unsigned Integers Instead of Floats

**CHOSEN:** Unsigned integers (U16, U32)
**REJECTED:** IEEE 754 floats

**Rationale:**
- SKAT-315E spec explicitly lists data types as "Unsigned16" and "Unsigned32"
- Floats produced garbage values (1e-45, 6e-29)
- Integers with scale factors match meter specs
- Most smart meters use integer representation to avoid floating-point errors

**Impact:** ✓ Realistic values produced

---

### Decision 2: Big-Endian Byte Order

**CHOSEN:** Big-endian (`>H`, `>I`)
**REASON:** Standard for network protocols and meter data

**Status:** ⚠️ NOT YET VALIDATED
**Concern:** Some extracted values unrealistic (PF > 1, frequency 0.179 Hz)

**TODO:** Test little-endian as alternative:
```python
# Change line 258:
# From: value = self.parse_unsigned_integer(record_data, byte_pos, 2, byte_order='>')
# To:   value = self.parse_unsigned_integer(record_data, byte_pos, 2, byte_order='<')
```

---

### Decision 3: Sequential Byte Mapping

**CHOSEN:** Parameters stored sequentially in record
```
Bytes 0-1:    Voltage_L1 (U16)
Bytes 2-3:    Voltage_L2 (U16)
...
Bytes 44-45:  Frequency (U16)
...
Bytes 54-57:  Phase_Angle_L2_L1 (U16)
```

**ASSUMPTION:** No padding/alignment between fields

**Status:** ⚠️ NOT YET VALIDATED
**Concern:** Frequency showing 0.179 Hz suggests this might be wrong

**How to Verify:**
1. Extract hex dump of first record
2. Manually verify byte positions
3. Compare with meter documentation

---

### Decision 4: Scale Factors Applied as Multiplication

**CHOSEN:** `scaled_value = raw_value * scale_factor`

**Examples:**
- Voltage: `6154 * 0.01 = 61.54 V` ✓ Makes sense
- Frequency: `17.9 * 0.01 = 0.179 Hz` ✗ Wrong (should be 50 Hz)

**Issue:** This works for voltage but fails for frequency
**Possible Causes:**
1. Frequency bytes are at wrong position
2. Frequency raw value is wrong due to byte order
3. Frequency uses different data type (signed instead of unsigned?)

---

### Decision 5: Use Python datetime for Date/Time Handling

**CHOSEN:** `datetime` objects for arithmetic
**REJECTED:** Manual string manipulation

**Rationale:**
```python
# With datetime:
current_dt = datetime(2024, 1, 11, 9, 26, 0)
for i in range(474):
    # Proper date rollover, month transition, year transition
    print(current_dt.strftime("%d/%m/%y %H:%M"))
    current_dt += timedelta(minutes=15)

# Without datetime (would need complex logic):
# Handle: 23:45 → 00:00 (next day)
# Handle: 31st Dec → 1st Jan (year change)
# More error-prone
```

**Impact:** ✓ Correct date handling, automatic rollover

---

### Decision 6: PARAMETERS as Class Constant

**CHOSEN:** Define as class-level constant list of tuples
```python
PARAMETERS = [
    ('Voltage_L1_V', 0, 'U16', 0.01, 'V', '1.0.32.7.0.255'),
    ...
]
```

**ADVANTAGES:**
- Easy to modify parameter list
- All info in one place (position, type, scale, unit, OBIS)
- Can be exported to JSON/CSV easily
- Dynamically build CSV headers from this list

**ALTERNATIVE REJECTED:** Individual hardcoded extractions
```python
# BAD - doesn't scale:
voltage_l1 = struct.unpack('>H', record[0:2])[0] * 0.01
voltage_l2 = struct.unpack('>H', record[2:4])[0] * 0.01
voltage_l3 = struct.unpack('>H', record[4:6])[0] * 0.01
...
```

---

### Decision 7: CSV Output Location & Structure

**CHOSEN:** Output to `csv/` subdirectory with same filename

**Structure:**
```
msrtest/
├── *.msr (input files)
├── msr_processor.py
└── csv/
    ├── filename1.csv (readings, type 1)
    ├── filename1_metadata.csv (metadata, type 2)
    ├── filename2.csv
    └── ...
```

**RATIONALE:**
- Keeps outputs organized separately from source
- Easy to delete and regenerate with `rm -rf csv/`
- Matches user requirement ("csv/ subfolder")
- Easier to batch process all CSVs later

**REJECTED:** Inline with source files
- Clutters source directory
- Hard to identify which files are inputs vs outputs

---

### Decision 8: Tab Delimiter with Quoted Fields

**CHOSEN:** Tab-separated values with `csv.QUOTE_ALL`
**REJECTED:** Comma-separated (CSV) or other delimiters

**Rationale:**
```
Why Tab:
- Handles commas in meter IDs (e.g., "PV-44, LOCATION")
- Cleaner for grepping and column extraction
- Can easily cut by column: cut -f5 file.csv

Why QUOTE_ALL:
- Consistent formatting
- Safe for special characters
- Excel/Calc imports cleanly
```

---

### Decision 9: Value Range Validation

**CHOSEN:** Validate extracted values against reasonable bounds

```python
# Line 298-302:
if -10000 <= scaled_value <= 10000:
    record[param_name] = scaled_value
else:
    record[param_name] = None  # Mark as invalid
```

**RATIONALE:**
- Catches byte order or position errors
- Prevents garbage data in output
- Silent failure (sets to None) rather than exception
- Allows processing to continue if some parameters wrong

**LIMITATIONS:**
- Bounds are loose (-10000 to 10000 covers many parameter types)
- Doesn't catch frequency = 0.179 Hz (within bounds)
- More specific validation needed per parameter

---

### Decision 10: Three Output Types (1, 2, 3)

**CHOSEN:** Configurable output via `--output-type` flag

**Rationale:**
- Type 1: Simple, human-readable, basic analysis
- Type 2: Complete data, needed for validation
- Type 3: Flexibility, generate both if needed

**ALTERNATIVE REJECTED:** Always generate both
- Slower for large deployments
- Extra files if not needed
- User wants choice

---

## Known Limitations & Trade-offs

### Limitation 1: Hardcoded Data Start Offset

**Current:** `data_start = 0x70b8`
**Issue:** Only works for files with this exact offset

**Future Improvement:**
- Auto-detect by looking for record patterns
- Or search for first parameter range that makes sense

### Limitation 2: Fixed Record Size

**Current:** `record_size = 183` (hardcoded)
**Issue:** Doesn't work if meter variant has different record structure

**Future Improvement:**
- Extract from file metadata if available
- Or make configurable parameter

### Limitation 3: No Confidence Scores

**Current:** Extracted values treated as fact

**Future Improvement:**
```python
record = {
    'Voltage_L1_V': 61.54,
    'Voltage_L1_confidence': 'high',  # Reasonable range
    'Frequency_Hz': 0.179,
    'Frequency_confidence': 'low',     # Outside expected range
}
```

### Limitation 4: Silent Failures on Invalid Data

**Current:** Invalid values become None

**Future Improvement:**
- Track which parameters failed parsing
- Generate validation report
- Log byte values that produced invalid results

---

## Testing Strategy

### Unit Testing Ideas

```python
def test_parse_unsigned_integer():
    # Test with known bytes
    data = bytes([0x00, 0x42])  # 66 in decimal
    result = processor.parse_unsigned_integer(data, 0, 2, '>')
    assert result == 66

def test_scale_factors():
    # Test voltage: 6154 * 0.01 = 61.54
    assert 6154 * 0.01 == 61.54

    # Test current: 3596 * (1/1800) ≈ 2.0
    assert abs(3596 * (1/1800.0) - 2.0) < 0.001
```

### Integration Testing Ideas

```python
def test_extract_profile_data():
    # Load test MSR file
    # Extract first record
    # Verify values in expected ranges
    assert len(records) == 474
    assert records[0]['Voltage_L3_V'] > 50  # Not 0
    assert records[0]['Frequency_Hz'] > 40  # Not 0.179
```

---

## Future Architecture Improvements

### Idea 1: Pluggable Parameter Definitions

```python
# Load from JSON instead of hardcoding
with open('parameters.json') as f:
    self.PARAMETERS = json.load(f)['skat315e']

# Switch between meter models easily:
processor = MSRFileProcessor(
    input_dir='.',
    meter_model='skat315e'  # or 'hexing_hxf300'
)
```

### Idea 2: Metadata Analysis Pipeline

```python
# Generate statistics/validation report
analyzer = MetadataAnalyzer(csv_dir)
report = analyzer.analyze()

# Report contains:
# - Value ranges per parameter
# - Missing/invalid count
# - Confidence scores
# - Byte position verification results
```

### Idea 3: Visualization

```python
# Generate plots
plotter = CSVPlotter(csv_dir)
plotter.plot_power_over_time('out.png')
plotter.plot_voltage_distribution('out.png')
```

---

## Debugging Guide for Future Developers

### If Values Look Wrong

1. **Check byte order first:**
   ```python
   # Try little-endian
   value = self.parse_unsigned_integer(record_data, byte_pos, 2, byte_order='<')
   ```

2. **Check byte positions:**
   ```python
   # Print raw hex
   print(record_data[0:60].hex())
   # Manually extract and test each parameter
   ```

3. **Check scale factors:**
   ```python
   # If value is off by 100x, scale factor might be inverted
   # E.g., instead of * 0.01, try / 0.01 or * 100
   ```

4. **Check data type:**
   ```python
   # If values too large, might be U32 not U16
   # If negative allowed, might be signed (I16/I32) not unsigned (U16/U32)
   ```

### If Processing Hangs or Crashes

1. Check file size: `ls -lh *.msr`
2. Check offset calculation: Is 0x70b8 valid?
3. Check record size: Are we reading past EOF?
4. Add debug output in loop:
   ```python
   if offset % (record_size * 100) == 0:
       print(f"Processing record {offset // record_size}...")
   ```

---

## Dependencies & Assumptions

**Dependencies:**
- Python 3.6+ (f-strings, pathlib)
- Standard library only (struct, datetime, csv, re, argparse)
- No external packages required

**Assumptions:**
- Files are little-endian structure (DLMS/COSEM standard)
- Records are 183 bytes each
- Profile data starts at 0x70b8
- 21 parameters per record in sequential order
- Scale factors are applied by multiplication
- All timestamps in ddmmyyhhhmmss format

**If assumptions violated:** Script will produce wrong output without error

---

## Version History

| Version | Date | Status | Key Changes |
|---------|------|--------|-------------|
| 1.0 | 2025-10-31 | Functional but Unvalidated | Initial implementation, parameter extraction corrected from floats to integers with scales |

---

## References

- SKAT-315E Specification: `/docs/SKAT-315E TIRP*.pdf`
- DLMS/COSEM Standard: IEC 62056-62 (external)
- OBIS Code System: IEC 61334-6 (external)
- Previous Analysis: `msr_complete_analysis.md`

---

**Prepared by:** Claude Code Assistant
**Date:** 2025-10-31
**For:** Future development and validation of MSR processor
