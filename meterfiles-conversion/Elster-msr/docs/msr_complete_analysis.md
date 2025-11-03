# ELSTER A3 ALPHA MSR FILE DECIPHERMENT - COMPLETE ANALYSIS

## Overview

The `.msr` format used by Elster A3 Alpha electrical meters encodes 15-minute interval metering data using the **DLMS/COSEM protocol** (Device Language Message Specification / Companion Specification for Energy Metering).

---

## File Structure

### 1. ASCII Header Section (Offset 0x000 - 0x120)
Contains readable metadata:
- Device identification: `HEADERA3R`
- Meter Location ID (customer identifier, POD code, or serial)
- Meter Reading ID (unique identifier)
- **Timestamp: `ddmmyyhhhmmss` format** (dd/mm/yy hh:mm:ss)
- Protocol marker: `EEM` (Energy/Electricity Meter)
- Serial numbers and configuration

**Example:** `110124092601` = `01/11/24 09:26:01`

### 2. Binary Metadata Section (Offset 0x120 - 0x600)
- **Profile Parameter Definition Table** starting at offset **0x456**
- Contains 30+ parameter definitions
- Each entry: **18 bytes** with structure:
  - Bytes 0-1: Class ID : Attribute ID (e.g., `01 08`, `02 08`, ... `35 08`)
  - Bytes 2-17: Configuration values for each parameter

**Parameter Definition Pattern:**
```
Offset 0x456: 01 08 [config bytes...]  → Class 01, Attribute 08
Offset 0x468: 02 08 [config bytes...]  → Class 02, Attribute 08
Offset 0x47a: 03 08 [config bytes...]  → Class 03, Attribute 08
...
Offset 0x5f4: 35 08 [config bytes...]  → Class 35, Attribute 08
```

### 3. Profile Data Section (Offset ~0x7000 - ~0x1c000)
Contains the actual metering data:
- **15-minute interval readings** (96 readings per day)
- Each record contains:
  - **4 power values** (IEEE 754 single-precision floats, little-endian)
  - **Metadata/timestamp information**
  - Status markers and intervals

**Record Structure (32 bytes):**
```
Offset  Size   Type        Description
------  ----   ----        -----------
0-4     4      float (LE)  Active Power Phase 1 (kW)
4-8     4      float (LE)  Active Power Phase 2 (kW)
8-12    4      float (LE)  Reactive Power Phase 1 (kVAr)
12-16   4      float (LE)  Reactive Power Phase 2 (kVAr)
16-24   8      bytes       Metadata, status, timestamp
24-32   8      bytes       Additional data
```

### 4. Footer Section (Offset ~0x1c300+)
- Contains "HEADEREND FILE" marker
- Checksums and end-of-file markers

---

## DLMS Decoder Reference

The DLMS/COSEM protocol uses type tags to identify data formats:

| Type Code | Name | Format | Example |
|-----------|------|--------|---------|
| `09` | Octet String | `09` + length + string | `09083237383732333036` → `"27872306"` |
| `06` | Double-long Unsigned | `06` + 4 bytes (big-endian) | `0600000A26` → `2598` |
| `12` | Long Unsigned | `12` + 2 bytes (big-endian) | `120501` → `1281` |
| `0A` | Long Octet String | `0A` + 2-byte length + string | - |
| `05` | Long Integer | `05` + 2 bytes signed (BE) | - |
| `0C` | Integer | `0C` + 4 bytes signed (BE) | - |

---

## Decoded Format: Tab-Separated (PRN) Output

### Column Structure
```
Meter_ID | Date | Time | Interval | Active_P1 | Active_P2 | Reactive_P1 | Reactive_P2
---------|------|------|----------|-----------|-----------|-------------|------------
String   | String | String | Int | Float | Float | Float | Float
(padded)  | dd/mm/yy | hh:mm | 15 | kW | kW | kVAr | kVAr
```

### Example Rows
```
"     1234567890"	"01/11/24"	"00:15"	15	0.131500000000000	0.000000000000000	0.000000000000000	0.000000000000000
"     1234567890"	"01/11/24"	"00:30"	15	0.131600000000000	0.000000000000000	0.000000000000000	0.000000000000000
"     1234567890"	"01/11/24"	"00:45"	15	0.526300000000000	0.000000000000000	0.000000000000000	0.000000000000000
```

---

## Analysis Results

### TEST1.MSR

**File Information:**
- **Meter ID:** `1234567890`
- **Reading ID:** `14834082`
- **Timestamp:** `01/11/24 09:26:01`
- **File Size:** 115,712 bytes
- **Status:** ✅ **VALID DATA**

**Sample Data Rows:**

| Time | Active P1 (kW) | Active P2 (kW) | Reactive P1 (kVAr) | Reactive P2 (kVAr) |
|------|----------------|----------------|-------------------|-------------------|
| 00:15 | 0.1315 | 0.0000 | 0.0000 | 0.0000 |
| 00:30 | 0.1316 | 0.0000 | 0.0000 | 0.0000 |
| 00:45 | 0.5263 | 0.0000 | 0.0000 | 0.0000 |
| 01:00 | 0.5262 | 0.0000 | 0.0000 | 0.0000 |
| 01:15 | 0.5263 | 0.0000 | 0.0000 | 0.0000 |
| 01:30 | 0.5264 | 0.0000 | 0.0000 | 0.0000 |

**Interpretation:**
- ✅ Contains valid consumption data
- **Active Power L1:** 0.13-0.53 kW range
- **Active Power L2:** 0 kW (single phase or disconnected)
- **Reactive Power:** 0 kVAr (no reactive load)
- **Pattern:** Variations between 0.13 kW and 0.53 kW suggest real consumption fluctuation over the time period

---

### TEST2.MSR

**File Information:**
- **Meter ID:** `PV-1031` (Point of Delivery code)
- **Reading ID:** `14648388`
- **Timestamp:** `01/11/24 09:41:01`
- **File Size:** 116,480 bytes
- **Status:** ⚠️ **SPARSE/ZERO DATA**

**Sample Data Rows:**

| Time | Active P1 (kW) | Active P2 (kW) | Reactive P1 (kVAr) | Reactive P2 (kVAr) |
|------|----------------|----------------|-------------------|-------------------|
| 00:15 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 00:30 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 00:45 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 01:00 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |

**Interpretation:**
- ⚠️ File structure is valid but contains mostly zero values
- ❌ No active power readings in sampled timeframe
- **Possible reasons:**
  - Reading taken during off-peak period with no consumption
  - Meter was disconnected/not operational
  - Data collection failure for this time period
  - Location may be a non-residential or commercial site with scheduled operations

---

## Key Findings

| Aspect | test1.msr | test2.msr |
|--------|-----------|-----------|
| **Structure** | ✅ Valid DLMS/COSEM | ✅ Valid DLMS/COSEM |
| **Meter ID Type** | Numeric (1234567890) | POD Code (PV-1031) |
| **Data Quality** | ✅ Valid readings | ⚠️ Mostly zeros |
| **Active Power** | 0.13-0.53 kW | 0.00 kW |
| **Timestamps** | Properly encoded | Properly encoded |
| **Record Count** | Complete dataset | Complete but empty |

---

## Decoding Parameters

**Parameter Definition Table Structure** (Found at offset 0x456):

The 30+ entries (Classes 01-35 with Attribute 08) map to standard DLMS/COSEM objects, likely including:

- **Classes 01-02:** Active Power measurements (L1, L2)
- **Classes 03-04:** Reactive Power measurements (L1, L2)
- **Classes 05-0F:** Voltage, Current, Power Factor measurements
- **Classes 10-1F:** Energy counters and cumulative values
- **Classes 20-2F:** Time/date, device status, configuration
- **Classes 30-35:** Additional parameters and metadata

Each class corresponds to specific OBIS codes (e.g., `1-0:1.7.0` for Active Power L1).

---

## Conclusion

Both `test1.msr` and `test2.msr` are **valid Elster A3 Alpha meter files** encoded in DLMS/COSEM format. The files contain structured 15-minute interval metering data that can be decoded using:

1. **DLMS type decoders** for header and metadata
2. **IEEE 754 float parsing** (little-endian) for power values
3. **Timestamp extraction** from encoded metadata bytes

**test1.msr** contains actual consumption data showing real variations, while **test2.msr** represents a period with no consumption or meter inactivity.

