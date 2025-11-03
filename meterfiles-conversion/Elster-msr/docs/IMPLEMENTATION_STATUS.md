# MSR Processor Implementation Status & Future Work

**Last Updated:** 2025-10-31
**Status:** PARTIALLY COMPLETE - Requires Validation
**Priority:** Validate parameter extraction against known reference data

---

## Project Overview

Converting Elster A3 Alpha electrical meter MSR files (binary DLMS/COSEM format) to CSV format for analysis of 15-minute interval metering data.

**Files:**
- Working directory: `/home/fidel/Documents/negocios/peru/CesarChuyes/POC/msrtest/`
- Master script: `/home/fidel/Documents/negocios/peru/CesarChuyes/POC/msr_processor.py`
- Test data: 11 MSR files in `/home/fidel/Documents/negocios/peru/CesarChuyes/POC/msrtest/` (*.msr)
- Specification: `/home/fidel/Documents/negocios/peru/CesarChuyes/POC/docs/SKAT-315E TIRP Meter Definition of COSEM objects and OBIS codes v1.00.pdf`
- Config mapping: `/home/fidel/Documents/negocios/peru/CesarChuyes/POC/docs/MAPPING_CONFIG.json`

---

## Current Implementation Status

### ✓ COMPLETED

1. **Binary File Structure Analysis**
   - Record size: 183 bytes (confirmed)
   - Data start offset: 0x70b8 (confirmed empirically)
   - Record breakdown:
     - Bytes 0-69: 21 meter parameters
     - Bytes 70-119: Reserved/additional parameters
     - Bytes 120-182: Metadata (63 bytes)

2. **Header Extraction**
   - Meter ID extraction: Working (PV-xxx, DV-xxx, numeric formats)
   - Reading ID (8 digits): Working
   - Timestamp extraction (ddmmyyhhhmmss format): Working

3. **Parameter Mapping (SKAT-315E Compliant)**
   - 21 parameters defined with:
     - Byte positions
     - Data types (U16, U32)
     - Scale factors
     - Units
     - OBIS codes

4. **Output CSV Generation**
   - Type 1: Readings CSV (4 basic power parameters)
   - Type 2: Metadata CSV (all 21 parameters, wide format)
   - Type 3: Both readings and metadata
   - Date/Time handling: Proper formatting (dd/mm/yy hh:mm)
   - 15-minute interval tracking: Correct with date rollover

5. **Data Parsing**
   - Changed from IEEE 754 floats to unsigned integers
   - Applied scale factors per SKAT-315E spec
   - Value range validation (-10000 to 10000)
   - Error handling for missing/invalid data

### ⚠️ PARTIALLY VERIFIED

The following improvements were made but **CANNOT BE CONFIRMED AS CORRECT** without comparison data:

1. **Scale Factor Application**
   - Voltages: 0.01 (divide by 100) → Range should be 0-300V
   - Currents: 1/1800 (CT ratio) → Range should be 0-100A
   - Active Power: 0.001 → Values like 46.598 kW produced
   - Reactive Power: 0.001 → Values like 0.0 kVAr produced
   - Frequency: 0.01 → Values like 0.179 Hz produced (SUSPICIOUS)
   - Power Factor: 0.001 → Values like 1.575 produced (SHOULD BE 0-1)

   **CONCERN:** Some outputs are outside expected ranges (frequency 0.179 Hz is wrong, PF > 1 is impossible)

2. **Byte Position Mapping**
   - Positions assigned empirically from SKAT-315E document structure
   - No actual test data with known values to verify against

3. **Data Type Interpretation**
   - Assuming all voltages/currents are Unsigned16
   - Assuming all power values are Unsigned32
   - **NOT VERIFIED** - spec document shows tables but doesn't specify actual byte order in records

### ❌ NOT VALIDATED

Critical items that need verification:

1. **Correct Byte Order**
   - Currently using: Big-endian (`>H`, `>I`)
   - Possible alternatives: Little-endian (`<H`, `<I`)
   - **How to verify:** Compare extracted values against meter display or known reference

2. **Correct Byte Positions**
   - Current mapping based on parameter order in spec doc
   - Assumption: Parameters are stored sequentially in record
   - **How to verify:**
     - Analyze raw hex dumps of MSR files
     - Compare extracted values against other meter software output
     - Use meter documentation for actual record structure

3. **Scale Factor Direction**
   - Are we multiplying or dividing?
   - Current approach: `value * scale_factor`
   - Example: Raw 6154 * 0.01 = 61.54V (SEEMS CORRECT)
   - **How to verify:** Compare with meter display readings

4. **Metadata Extraction Correctness**
   - Current output shows realistic-looking values
   - Example row from test file:
     ```
     Voltage_L1_V: 0.0
     Voltage_L3_V: 61.54
     Current_L1_A: 1.998
     Current_L3_A: 36.267
     Total_Active_Power_kW: 46.598
     Frequency_Hz: 0.179  ← UNREALISTIC!
     Power_Factor_Total: 1.575  ← INVALID (>1)!
     ```
   - **CONCLUSION:** Current parsing is definitely WRONG

---

## Known Issues & Concerns

### Issue 1: Unrealistic Extracted Values

**Problem:** Some extracted parameters are clearly wrong:
- Frequency: 0.179 Hz (should be 50 Hz or 60 Hz for power systems)
- Power Factor: 1.575 (should be 0-1)
- Voltage L1 & L2: 0.0V (suspicious)

**Possible Causes:**
1. Byte positions are wrong
2. Byte order is wrong (big-endian vs little-endian)
3. Data type is wrong (U16 vs U32, signed vs unsigned)
4. Scale factors are in wrong direction (divide instead of multiply)
5. Record structure has unexpected padding/alignment

**How to Debug:**
- Generate hex dump of first record
- Compare raw bytes against known good values from meter
- Test all 8 byte-order/data-type combinations

### Issue 2: No Reference Data for Validation

**Problem:** Cannot confirm extraction is correct without:
- Same MSR files processed by official Elster software
- Meter display readings from when file was captured
- Other meter reading tools' output
- Technical documentation detailing exact record format

**Solution:** Need to:
1. Find reference implementation
2. Obtain meter display screenshots at time of reading
3. Contact meter manufacturer for format details
4. Analyze multiple meter models if available

### Issue 3: Meter ID Extraction Issues

**Observation:** Some meter IDs being extracted as numeric strings:
- Expected: "PV-148", "DV-536"
- Getting: "1408858811", "1345373411" (some files)

**Possible Cause:** Regex pattern matching in header is too greedy

---

## Data Structure Reference

### SKAT-315E Meter Parameters (From PDF)

**Section 6: Instantaneous Data** defines 21 parameters:

| Index | OBIS Code | Parameter | Type | Scale | Unit | Min | Max |
|-------|-----------|-----------|------|-------|------|-----|-----|
| 1 | 1.0.32.7.0.255 | Voltage_L1_V | U16 | 0.01 | V | 0 | 300 |
| 2 | 1.0.52.7.0.255 | Voltage_L2_V | U16 | 0.01 | V | 0 | 300 |
| 3 | 1.0.72.7.0.255 | Voltage_L3_V | U16 | 0.01 | V | 0 | 300 |
| 4 | 1.0.31.7.0.255 | Current_L1_A | U16 | 1/1800 | A | 0 | 100 |
| 5 | 1.0.51.7.0.255 | Current_L2_A | U16 | 1/1800 | A | 0 | 100 |
| 6 | 1.0.71.7.0.255 | Current_L3_A | U16 | 1/1800 | A | 0 | 100 |
| 7 | 1.0.15.7.0.255 | Total_Active_Power | U32 | 0.001 | kW | -10 | 10000 |
| 8 | 1.0.21.7.0.255 | Active_Power_L1 | U32 | 0.001 | kW | -10 | 10000 |
| 9 | 1.0.41.7.0.255 | Active_Power_L2 | U32 | 0.001 | kW | -10 | 10000 |
| 10 | 1.0.61.7.0.255 | Active_Power_L3 | U32 | 0.001 | kW | -10 | 10000 |
| 11 | 1.0.3.7.0.255 | Total_Reactive_Power | U32 | 0.001 | kVAr | -10000 | 10000 |
| 12 | 1.0.23.7.0.255 | Reactive_Power_L1 | U32 | 0.001 | kVAr | -10000 | 10000 |
| 13 | 1.0.43.7.0.255 | Reactive_Power_L2 | U32 | 0.001 | kVAr | -10000 | 10000 |
| 14 | 1.0.63.7.0.255 | Reactive_Power_L3 | U32 | 0.001 | kVAr | -10000 | 10000 |
| 15 | 1.0.14.7.0.255 | Frequency_Hz | U16 | 0.01 | Hz | 45 | 65 |
| 16 | 1.0.13.7.0.255 | Power_Factor_Total | U16 | 0.001 |  | 0 | 1 |
| 17 | 1.0.33.7.0.255 | Power_Factor_L1 | U16 | 0.001 |  | 0 | 1 |
| 18 | 1.0.53.7.0.255 | Power_Factor_L2 | U16 | 0.001 |  | 0 | 1 |
| 19 | 1.0.73.7.0.255 | Power_Factor_L3 | U16 | 0.001 |  | 0 | 1 |
| 20 | 1.0.81.7.1.255 | Phase_Angle_L2_L1 | U16 | 0.1 | ° | -180 | 180 |
| 21 | 1.0.81.7.2.255 | Phase_Angle_L3_L1 | U16 | 0.1 | ° | -180 | 180 |

**Current Implementation:** See `MSRFileProcessor.PARAMETERS` in msr_processor.py (lines 70-110)

---

## Validation Strategy

### Step 1: Byte Order Verification

**Method 1: Test all combinations**
```python
# Test each parameter with 4 byte-order combinations
# For Voltage_L1_V (bytes 0-1):
raw_bytes = record[0:2]

# Try all combinations:
big_u16 = struct.unpack('>H', raw_bytes)[0]      # Current
little_u16 = struct.unpack('<H', raw_bytes)[0]
big_i16 = struct.unpack('>h', raw_bytes)[0]
little_i16 = struct.unpack('<h', raw_bytes)[0]

# Apply scales and check if results match expected range
```

**Method 2: Compare with known good data**
- If meter displays 230.5V on L1
- Check which interpretation produces 230.5V

### Step 2: Byte Position Verification

**Method 1: Pattern Recognition**
- Extract all 4 U16 voltage values (bytes 0-7)
- Should be similar magnitude (phase A, B, C typically 220-240V)
- If all 4 values show same pattern, byte positions might be right

**Method 2: Test with Multiple Files**
- If byte positions are wrong, all files show garbage
- If some files show realistic patterns, positions might be correct
- Look for outliers that suggest parsing error

### Step 3: Value Range Validation

Add validation checks to catch impossible values:

```python
PARAMETER_RANGES = {
    'Voltage_*_V': (0, 300),
    'Current_*_A': (0, 100),
    'Frequency_Hz': (45, 65),
    'Power_Factor_*': (0, 1),
    '*_Power_*': (-10000, 10000),
}

# Flag any values outside ranges
if not (min_val <= value <= max_val):
    log_warning(f"Out-of-range value: {param}={value}")
```

### Step 4: Cross-Reference with Other Sources

**Option 1: Official Software**
- Find SKAT-315E meter reading software
- Process same MSR files
- Compare output

**Option 2: DLMS/COSEM Libraries**
- Use official Python DLMS libraries
- See if they can parse MSR files
- Compare interpreted values

**Option 3: Meter Manufacturer**
- Contact Elster/Hexing customer support
- Request technical documentation
- Ask for example decoded data

---

## File Locations & Access

### Test Data
```
/home/fidel/Documents/negocios/peru/CesarChuyes/POC/msrtest/
├── *.msr (11 test files)
├── msr_processor.py (working copy)
├── csv/ (output folder)
└── MSR_PROCESSING_LOG.md
```

### Documentation
```
/home/fidel/Documents/negocios/peru/CesarChuyes/POC/docs/
├── SKAT-315E TIRP Meter Definition.pdf (SPECIFICATION)
├── MAPPING_CONFIG.json (Parameter definitions)
├── msr_complete_analysis.md (Previous analysis)
└── IMPLEMENTATION_STATUS.md (THIS FILE)
```

### Master Script
```
/home/fidel/Documents/negocios/peru/CesarChuyes/POC/msr_processor.py
```

---

## Usage & Commands

### Run Current Implementation

```bash
cd /home/fidel/Documents/negocios/peru/CesarChuyes/POC/msrtest/

# Type 1: Readings only (4 power parameters, simple format)
python3 msr_processor.py . --output-type 1

# Type 2: Metadata only (all 21 parameters, wide format) ← FOR VALIDATION
python3 msr_processor.py . --output-type 2

# Type 3: Both readings and metadata
python3 msr_processor.py . --output-type 3
```

### Output Location
```
/home/fidel/Documents/negocios/peru/CesarChuyes/POC/msrtest/csv/
```

### Inspect Output
```bash
# Check headers
head -1 csv/A3R*.csv

# Check first data row
head -2 csv/A3R*.csv | tail -1

# Compare values across files
head -3 csv/A3R*.csv | grep "Frequency_Hz"
```

---

## Next Steps for Completion

### Priority 1: VALIDATE EXTRACTION (CRITICAL)

1. [ ] Obtain reference data (meter display or other software output)
2. [ ] Test byte order combinations on one file
3. [ ] Verify realistic values for all 21 parameters
4. [ ] Fix any byte position or scale factor errors
5. [ ] Document findings in this file

### Priority 2: FIX KNOWN ISSUES

1. [ ] Fix meter ID extraction regex (remove numeric extraction if wrong)
2. [ ] Add value range validation and warning logs
3. [ ] Handle edge cases (missing data, corrupt records)
4. [ ] Test on meter models other than SKAT-315E if available

### Priority 3: IMPROVE ROBUSTNESS

1. [ ] Auto-detect record start offset instead of hardcoding 0x70b8
2. [ ] Add optional byte-order parameter for testing
3. [ ] Create detailed hex dump debugging output
4. [ ] Add sample output comparison mode

### Priority 4: DOCUMENTATION

1. [ ] Create validation report once data is confirmed correct
2. [ ] Document final byte positions and data types
3. [ ] Add processing tips and troubleshooting guide
4. [ ] Create reference data comparison samples

---

## Code Organization

### Key Classes & Methods

**MSRFileProcessor** (main class)
- `PARAMETERS`: List of 21 parameter definitions (line 70)
- `parse_unsigned_integer()`: Parse U16/U32 from bytes (line 201)
- `extract_profile_data()`: Extract records using PARAMETERS (line 227)
- `generate_metadata_csv()`: Output all parameters (line 356)

**Parameter Definition Format**
```python
(
    'Parameter_Name',           # Display name
    byte_position,              # Start byte in record
    'U16' or 'U32',            # Data type
    scale_factor,              # Multiply by this after parsing
    'unit',                    # Unit string
    'OBIS_CODE'               # OBIS reference
)
```

---

## References

1. **SKAT-315E TIRP Specification**
   - Location: `/docs/SKAT-315E TIRP Meter Definition of COSEM objects and OBIS codes v1.00.pdf`
   - Section 6: Instantaneous Data (Page 10)
   - Contains parameter definitions and OBIS codes

2. **DLMS/COSEM Protocol**
   - Device Language Message Specification
   - Companion Specification for Energy Metering
   - Used by Elster meters for data encoding

3. **MAPPING_CONFIG.json**
   - Contains detailed parameter metadata
   - Scale factors and validation ranges
   - Example validation samples (but not from actual test data)

4. **Previous Analysis**
   - File: `msr_complete_analysis.md`
   - Contains initial file structure analysis
   - Record size and offset information

---

## Questions for Next Session

1. Can we find reference data to validate extraction?
2. Should we try little-endian byte order?
3. Are there other meter models to test with?
4. Is there official Elster software available for comparison?
5. Can we contact the meter manufacturer for technical details?

---

## Summary

Current status: **FUNCTIONAL BUT UNVALIDATED**

The script successfully:
- ✓ Reads MSR files
- ✓ Extracts 21 parameters per record
- ✓ Generates proper CSV output
- ✓ Handles 15-minute intervals with correct date rollover

But it CANNOT be confirmed correct because:
- ✗ No reference data to validate against
- ✗ Some extracted values are unrealistic (frequency 0.179 Hz, PF > 1)
- ✗ Byte positions and order not confirmed

**CRITICAL NEXT STEP:** Find a way to validate parameter extraction (reference software, meter display screenshots, or technical documentation)

---

**Document Version:** 1.0
**Last Review:** 2025-10-31
**Prepared by:** Claude Code Assistant
