# Load Profile Extraction Scripts - Technical Documentation

**See `00_OVERVIEW.md` for project overview and quick start guide.**

This document provides technical details about the load profile extraction implementation.

**Last Updated:** 2025-11-03
**Current Version:** 2.0 (Batch processing + TimescaleDB optimization)

## What the Scripts Do

### extract_profiles.py (MAIN SCRIPT - Version 2.0)
**Purpose:** Extract electrical load profiles with scaled values, optimized for TimescaleDB

**Supported Input Modes:**
1. **Single CFG file:** `python extract_profiles.py /path/to/file.cfg`
2. **Directory of CFG files:** `python extract_profiles.py /path/to/directory/` (asks for confirmation)

**Processing Workflow (per CFG file):**
1. Load CFG JSON file
2. Find all ProfileGeneric templates (limited to first 2 profiles via `max_profiles = 2`)
3. For each profile:
   - Extract FF02 (Buffer) - contains raw time-series data
   - Extract FF03 (Capture Objects) - contains list of DLMS addresses being measured
4. Parse Capture Objects to get DLMS addresses in order
5. Decode Buffer:
   - Find timestamp markers (09 0C pattern)
   - Parse 12-byte DLMS timestamps
   - Extract up to 8 values per record
   - Match each value to its address from Capture Objects
6. Apply scale factors using `dlms_address_mapper.py`
7. Export to CSV with TimescaleDB-optimized format

**Output Format (TimescaleDB-Optimized):**
- **Filename:** `{METER_ID}_profile_{N}.csv` (e.g., `27872284_profile_1.csv`)
- **Columns:** `Meter_ID, Timestamp, [Measurements...], Profile`
- **Single timestamp column** (no redundant date/time splits)
- **Proper scaling:** Raw 2267 → 226.7V, Raw 78 → 0.078A
- **Per-file meter ID** - Each device gets its own meter ID in data

**Example Output (Profile 2):**
```
Meter_ID,Timestamp,V-L1,V-L2,V-L3,I-L1,I-L2,I-L3,power factor,Profile
27872284,2025-08-03 00:00:00,226.7000,227.8000,225.2000,0.0780,0.0020,0.0020,0.8640,2
```

**Output Directory Logic:**
- **Single file, no --output-dir flag:** Creates `output/` in same directory as CFG file
- **Directory mode, no --output-dir flag:** Creates `output/` inside input directory
- **Custom --output-dir:** Uses specified directory (absolute or relative)

### extract_rawprofiles.py (REFERENCE SCRIPT)
**Purpose:** Extract all profiles with raw values and generic headers (no scaling)

**Output:**
- All ProfileGeneric templates (4 for test2.cfg, 2 for test1.cfg)
- Generic headers: `Value_1_Raw, Value_2_Raw, ...`
- Raw values: `2267, 78, 864` (unscaled)
- Files suffixed with `_raw.csv`

**Example Output:**
```
Timestamp,Date,Time,Value_1_Raw,Value_2_Raw,Value_3_Raw,Value_4_Raw,Value_5_Raw,Value_6_Raw,Value_7_Raw,Profile
2025-08-03T00:00:00,2025-08-03,00:00:00,2267,2278,2252,78,2,2,864,2
```

---

## Critical Gap: Scale Factors

### The Problem
**Scale factors are currently hardcoded** in `src/dlms_address_mapper.py`:
```python
'0100201900FF': ('V-L1', 0.1, ''),      # Scale: 0.1
'01001F1900FF': ('I-L1', 0.001, ''),    # Scale: 0.001
'0100011900FF': ('Imported Active Power', 0.0001, 'kw'),  # Scale: 0.0001
```

### How Scales Were Determined
The scales were **reverse-engineered from reference model files** by comparing:
- Raw value 2267 → Expected 226.7 → Scale = 0.1
- Raw value 78 → Expected 0.078 → Scale = 0.001
- Raw value 169 → Expected 0.0169 → Scale = 0.0001

**This is NOT ideal** because:
1. ❌ Scales are hardcoded - won't work for different meter types
2. ❌ Unknown addresses default to scale 1.0 - may be wrong
3. ❌ If meter has different profile configurations, scales may not match

### Where Scales Might Be Stored

Investigate the **CFG JSON structure** for:

1. **Attribute Descriptors** - DLMS objects may have metadata in the CFG defining:
   - Scaling factors
   - Units
   - Data types
   - Ranges/limits

2. **Profile Templates** - ProfileGeneric templates might include:
   - Capture Objects (FF03) - Currently only extracting addresses, not full metadata
   - Profile Descriptor (FF01) - May contain scale information
   - Other FF** items with definition data

3. **Unit Objects** - DLMS Unit class (0x03, 0x04) might have:
   - Scale factor definitions
   - Unit definitions
   - Attribute metadata

4. **DataItem structure** - Each DataItem may have:
   - Hidden "Scale" or "Unit" field
   - "Descriptor" or "Metadata" field
   - Attribute definitions

### What to Search For

In the CFG file, look for DataItems where:
- **ID** contains `FF01`, `FF04`, `FF05` (profile metadata, capture period, capture objects with metadata)
- **Name** contains: "scale", "factor", "unit", "descriptor", "attribute", "range"
- **Value** contains hex patterns that might encode scale information
- Relationship between addresses and scale definitions

---

## New Features (Version 2.0)

### Batch Processing
**Process entire directory of CFG files at once:**

```bash
python scripts/extract_profiles.py /home/user/meters/configs/
```

**What happens:**
1. Script detects directory input
2. Finds all `*.cfg` files
3. Lists them with count
4. Asks user: "Process all N files? (y/n):"
5. If 'y': processes each file maintaining per-file meter ID
6. If 'n': cancels without processing
7. Shows batch summary (X/Y files processed)

### Smart Output Directory
- **No --output-dir flag with file:** Creates `output/` in same location as CFG
- **No --output-dir flag with directory:** Creates `output/` inside that directory
- **With --output-dir flag:** Uses specified path (absolute or relative)

### TimescaleDB Optimization
- **Single Timestamp column** - TimescaleDB expects one time-ordering key
- **Meter_ID as first column** - Easier identification and filtering
- **No redundant date/time columns** - Saves space, better compression
- **Tab-delimited format** - Native TimescaleDB compatibility

### Example Usage Scenarios

**Single meter from test directory:**
```bash
python scripts/extract_profiles.py test/test1.cfg
# Creates: test/output/27872306_profile_1.csv, test/output/27872306_profile_2.csv
```

**All meters in a location, custom output:**
```bash
python scripts/extract_profiles.py /data/sensors/HXF300/ --output-dir /results/timescale_import/
# Creates: /results/timescale_import/[multiple_meter_ids]_profile_*.csv
```

**Batch processing with built-in output folder:**
```bash
python scripts/extract_profiles.py /raw_data/cfg_files/
# After user confirmation:
# Creates: /raw_data/cfg_files/output/[meter_ids]_profile_*.csv
```

---

## What's Working Well

✅ **Buffer Parsing:**
- Correctly identifies 09 0C (timestamp) patterns
- Correctly extracts 12-byte DLMS timestamps
- Correctly extracts 4-byte (06) and 2-byte (12) values
- Handles variable-length prefixes in buffer

✅ **Capture Objects Parsing:**
- Correctly identifies 09 06 (6-byte address) patterns
- Extracts addresses in correct order
- Handles FF-suffixed addresses (0100201900FF)

✅ **Address-to-Measurement Mapping:**
- Maintains 1:1 correspondence between extracted addresses and values
- Applies scales consistently
- Generates proper headers

✅ **CSV Export (TimescaleDB-Optimized):**
- Single Timestamp column (no redundant date/time)
- Meter_ID as first column for easy identification
- Proper column ordering
- Filters out non-measurement metadata (device_logical_name, serial_number)
- Handles both profiles correctly
- Per-file meter ID in data (supports batch processing)

✅ **Batch Processing:**
- Directory detection (file vs. directory)
- User confirmation before processing multiple files
- Per-file processing with individual meter IDs
- Batch summary reporting (success/failures)
- All files output to common directory

✅ **Path Handling:**
- Automatic output folder creation in input location
- Relative and absolute path support
- Custom output directory via --output-dir flag
- Smart defaults based on input type

---

## What Needs Investigation

### Priority 1: Scale Factor Discovery
**Task:** Find where scale factors are stored in CFG file
- Examine FF01, FF04, FF05 items in ProfileGeneric templates
- Check if Capture Objects (FF03) contains more than just addresses
- Look for attribute descriptors or metadata sections
- Create script to extract scale information if found

### Priority 2: Validation
**Task:** Test with multiple meter types to verify:
- Current scale factors work for all test files
- Logic generalizes to different profiles
- Handling of unmapped addresses

### Priority 3: Robustness
**Task:** Improve error handling for:
- Unknown addresses (currently default to scale 1.0)
- Missing scale definitions
- Non-standard meter configurations

---

## File Locations

- **Main script:** `/scripts/extract_profiles.py`
- **Raw script:** `/scripts/extract_rawprofiles.py`
- **Address mapper:** `/src/dlms_address_mapper.py`
- **DLMS decoder:** `/src/dlms_decoder.py`
- **Test files:** `/test/test1.cfg`, `/test/test2.cfg`
- **Reference models:** `/test/models/test2-profile1.csv`, `/test/models/test2-profile2.csv`
- **Output:** `/output/load_profile_*.csv`, `/output/load_profile_*_raw.csv`

---

## Next Steps for Next Agent

1. **Investigate CFG Structure:**
   - Parse ALL DataItems (not just buffers and capture objects)
   - Look for scale/unit information in FF** items
   - Document structure findings

2. **Enhance Address Mapper:**
   - Extract scales from CFG instead of hardcoding
   - Create fallback mechanism for unknown addresses
   - Log warnings for unmapped values

3. **Test & Validate:**
   - Verify scales work across test files
   - Add unit tests for scale discovery
   - Test with reference model files

4. **Documentation:**
   - Document DLMS scale patterns if discovered
   - Create mapping of address ranges to scale formulas
   - Update address mapper comments with source information
