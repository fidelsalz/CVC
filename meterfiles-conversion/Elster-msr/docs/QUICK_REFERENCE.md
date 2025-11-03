# MSR Processor - Quick Reference Guide

**For developers resuming work on this project**

---

## Current State (2025-10-31)

✓ **Working:** File reading, CSV generation, date/time handling
⚠️ **Uncertain:** Parameter extraction correctness - needs validation
❌ **Problem:** Some extracted values are unrealistic (PF > 1, frequency 0.179 Hz)

---

## Quick Start

```bash
cd /home/fidel/Documents/negocios/peru/CesarChuyes/POC/msrtest

# Generate metadata CSV with all 21 parameters
python3 msr_processor.py . --output-type 2

# Check output
head -3 csv/A3R*.csv
```

---

## File Locations

| What | Where |
|------|-------|
| Working script | `/home/fidel/Documents/negocios/peru/CesarChuyes/POC/msrtest/msr_processor.py` |
| Master script | `/home/fidel/Documents/negocios/peru/CesarChuyes/POC/msr_processor.py` |
| Test MSR files | `/home/fidel/Documents/negocios/peru/CesarChuyes/POC/msrtest/*.msr` (11 files) |
| Meter spec | `/home/fidel/Documents/negocios/peru/CesarChuyes/POC/docs/SKAT-315E TIRP*.pdf` |
| This guide | `/home/fidel/Documents/negocios/peru/CesarChuyes/POC/docs/QUICK_REFERENCE.md` |
| Full status | `/home/fidel/Documents/negocios/peru/CesarChuyes/POC/docs/IMPLEMENTATION_STATUS.md` |

---

## Key Technical Details

### Record Structure (183 bytes)
```
Bytes 0-69:    21 meter parameters (voltages, currents, power, etc.)
Bytes 70-119:  Reserved/additional parameters
Bytes 120-182: Metadata (63 bytes) - currently stored as hex
```

### Data Start Location
```
Offset: 0x70b8 (28856 decimal)
Record Size: 183 bytes
```

### Current Parameters (from SKAT-315E spec)

| # | Parameter | Bytes | Type | Scale | Unit | OBIS Code |
|---|-----------|-------|------|-------|------|-----------|
| 1 | Voltage_L1_V | 0-1 | U16 | 0.01 | V | 1.0.32.7.0.255 |
| 2 | Voltage_L2_V | 2-3 | U16 | 0.01 | V | 1.0.52.7.0.255 |
| 3 | Voltage_L3_V | 4-5 | U16 | 0.01 | V | 1.0.72.7.0.255 |
| 4 | Current_L1_A | 6-7 | U16 | 1/1800 | A | 1.0.31.7.0.255 |
| 5 | Current_L2_A | 8-9 | U16 | 1/1800 | A | 1.0.51.7.0.255 |
| 6 | Current_L3_A | 10-11 | U16 | 1/1800 | A | 1.0.71.7.0.255 |
| 7 | Total_Active_Power_kW | 12-15 | U32 | 0.001 | kW | 1.0.15.7.0.255 |
| 8 | Active_Power_L1_kW | 16-19 | U32 | 0.001 | kW | 1.0.21.7.0.255 |
| 9 | Active_Power_L2_kW | 20-23 | U32 | 0.001 | kW | 1.0.41.7.0.255 |
| 10 | Active_Power_L3_kW | 24-27 | U32 | 0.001 | kW | 1.0.61.7.0.255 |
| 11 | Total_Reactive_Power_kVAr | 28-31 | U32 | 0.001 | kVAr | 1.0.3.7.0.255 |
| 12 | Reactive_Power_L1_kVAr | 32-35 | U32 | 0.001 | kVAr | 1.0.23.7.0.255 |
| 13 | Reactive_Power_L2_kVAr | 36-39 | U32 | 0.001 | kVAr | 1.0.43.7.0.255 |
| 14 | Reactive_Power_L3_kVAr | 40-43 | U32 | 0.001 | kVAr | 1.0.63.7.0.255 |
| 15 | Frequency_Hz | 44-45 | U16 | 0.01 | Hz | 1.0.14.7.0.255 |
| 16 | Power_Factor_Total | 46-47 | U16 | 0.001 | - | 1.0.13.7.0.255 |
| 17 | Power_Factor_L1 | 48-49 | U16 | 0.001 | - | 1.0.33.7.0.255 |
| 18 | Power_Factor_L2 | 50-51 | U16 | 0.001 | - | 1.0.53.7.0.255 |
| 19 | Power_Factor_L3 | 52-53 | U16 | 0.001 | - | 1.0.73.7.0.255 |
| 20 | Phase_Angle_L2_L1_deg | 54-55 | U16 | 0.1 | ° | 1.0.81.7.1.255 |
| 21 | Phase_Angle_L3_L1_deg | 56-57 | U16 | 0.1 | ° | 1.0.81.7.2.255 |

**Data Type Key:**
- U16 = Unsigned 16-bit integer (2 bytes, big-endian)
- U32 = Unsigned 32-bit integer (4 bytes, big-endian)

---

## Common Tasks

### Test Different Byte Orders

Current implementation uses big-endian (`>H`, `>I`). To test little-endian:

```python
# In MSRFileProcessor.parse_unsigned_integer()
# Change from:
fmt = f'{byte_order}H'  # >H = big-endian

# To test:
fmt = f'<H'  # <H = little-endian

# Then regenerate CSVs and check if values are more realistic
```

### Inspect Raw Record Data

```python
# Add to extract_profile_data() after line 246:
record_data = data[offset:offset+record_size]

# Print first 60 bytes as hex
print(f"Record hex: {record_data[0:60].hex()}")

# Extract and print raw Voltage_L1 bytes
voltage_l1_raw = struct.unpack('>H', record_data[0:2])[0]
print(f"Voltage_L1 raw: {voltage_l1_raw} (0x{voltage_l1_raw:04x})")
```

### Extract Single Parameter for All Records

```bash
# Show all Frequency values
cut -f18 csv/A3R*.csv | sort | uniq -c

# Show all Power Factor values
cut -f19 csv/A3R*.csv | sort | uniq -c
```

### Compare with Reference Data

When you have reference data (meter display, other software):

```bash
# Extract just the problematic column
cut -f18 csv/A3R_1234567890_20241101142626_metadata.csv | head -5

# Compare values:
# Reference shows: 50.0 Hz
# Our output shows: 0.179 Hz
# → Byte order or position is wrong!
```

---

## Troubleshooting

### Problem: All values are 0 or negative

**Cause:** Wrong byte order or data type
**Solution:** Try little-endian byte order

### Problem: Values are too large (e.g., voltage 65540V)

**Cause:** Using signed integer instead of unsigned
**Solution:** Ensure using U16/U32 not I16/I32

### Problem: Values are correct but off by factor

**Cause:** Scale factor is inverted
**Solution:**
```python
# If current shows 0.00056 but should be 1.8:
# Instead of: value * (1/1800)
# Try: value / (1/1800)
# Or: value * 1800
```

### Problem: Frequency is 0.179 Hz (should be 50-60)

**Diagnosis:** Definitely wrong byte position or order
**Debug:**
```python
# Frequency is at bytes 44-45
# Try extracting bytes 44-45 manually and testing all 4 combinations:
raw = record[44:46]
be_u16 = struct.unpack('>H', raw)[0]  # current
le_u16 = struct.unpack('<H', raw)[0]  # alternate
# Which one * 0.01 ≈ 50?
```

### Problem: Power Factor > 1 (should be 0-1)

**Diagnosis:** Byte position or scale factor wrong
**Debug:** Similar to frequency - test all combinations

---

## Testing Checklist

When resuming or modifying code:

- [ ] Run all 3 output types (1, 2, 3)
- [ ] Check for errors in MSR_PROCESSING_LOG.md
- [ ] Verify files were created in csv/ folder
- [ ] Check headers are present in CSV files
- [ ] Sample values look realistic (see value ranges below)
- [ ] Date/time progression is correct (15-min intervals)

### Expected Value Ranges

```
Voltage: 200-240 V
Current: 0-100 A
Active Power: 0-10000 kW
Reactive Power: -10000 to 10000 kVAr
Frequency: 48-52 Hz (50 Hz nominal)
Power Factor: 0-1.0
Phase Angle: -180 to 180 degrees
```

---

## Code Entry Points

**For modifications, edit these areas:**

1. **Add new parameters:** Line 70-110 in PARAMETERS list
2. **Change byte order:** Line 258, 260 (byte_order parameter)
3. **Change record offset:** Line 240 (data_start)
4. **Change record size:** Line 239 (if not 183)
5. **Add validation:** Line 298-302 (in extract_profile_data)

---

## Important Files

### msr_processor.py Structure
```python
class MSRFileProcessor:
    PARAMETERS = [...]           # Line 70: Parameter definitions

    def extract_header_info():   # Line 136: Get meter ID and timestamp
    def parse_timestamp():       # Line 169: Parse ddmmyyhhhmmss
    def parse_unsigned_integer():# Line 201: Parse U16/U32 from bytes
    def extract_profile_data():  # Line 227: Extract all records
    def generate_readings_csv(): # Line 295: Type 1 output
    def generate_metadata_csv(): # Line 356: Type 2 output
```

### Specification Reference
- **PDF:** SKAT-315E TIRP Meter Definition (pages 1-14)
- **Key Section:** Page 10 - "6. Instantaneous data"
- **Contains:** All 21 parameters, OBIS codes, data types

---

## Contact Points for Help

1. **Specification Details:** See SKAT-315E PDF (Section 6)
2. **Previous Analysis:** See msr_complete_analysis.md
3. **Implementation Status:** See IMPLEMENTATION_STATUS.md (full doc)
4. **Test Files:** 11 MSR files in `/msrtest/` folder

---

## Before Committing Changes

1. Test all 3 output types
2. Verify no errors in log
3. Check values are in expected ranges
4. Update IMPLEMENTATION_STATUS.md with findings
5. Document any changes to PARAMETERS or byte order
6. Note which combinations were tested

---

**Last Updated:** 2025-10-31
**Critical Issue:** Parameter extraction needs validation against reference data
