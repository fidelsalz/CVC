# Electrical Meter Data Parser Instructions

## Project Overview
I have electrical measurement files from two different meters that need to be converted to database format:

1. **Hexing Meter Files**: `.cfg` format (converts to `.xls` via HexView 4.0 Pro)
2. **Elster Meter Files**: `.msr` format (converts to `.prn` via Metercat)

Since I don't have access to the proprietary software, I need to reverse-engineer these formats and extract the data directly.

## Files Available
In the current directory, I should have:
- `.cfg` files (Hexing meter data - binary/proprietary format)
- `.msr` files (Elster meter data - binary/proprietary format)
- `.prn` files (converted Elster data - likely text format)
- `.xls` files (converted Hexing data - Excel format)

## Task Requirements

### Phase 1: File Analysis
1. **Examine all files** in the directory and identify their formats
2. **Analyze the converted files** (.prn and .xls) to understand the expected data structure
3. **Study the original files** (.cfg and .msr) to identify data patterns and structure

### Phase 2: Data Extraction
1. **Create parsers** for both .cfg and .msr formats
2. **Extract electrical measurements** including:
   - Timestamps
   - Voltage readings
   - Current measurements
   - Power consumption values
   - Energy totals
   - Demand intervals (if present)
   - Any other meter parameters

### Phase 3: Database Conversion
1. **Create a unified database schema** for all measurement data
2. **Convert all files** to a standardized format (CSV, Excel, or SQLite)
3. **Ensure data integrity** by comparing parsed results with converted files (where available)

## Expected Data Types
Electrical meter files typically contain:
- **Timestamps**: Date/time of measurements
- **Energy Values**: kWh readings, possibly with different tariff rates
- **Power Values**: kW demand readings
- **Voltage/Current**: V and A measurements
- **Power Factor**: Electrical efficiency metrics
- **Configuration Data**: Meter settings and parameters

## Deliverables
1. **Analysis Report**: Summary of file formats and structures discovered
2. **Parser Scripts**: Python/code to extract data from .cfg and .msr files
3. **Database Files**: Clean, organized measurement data in database format
4. **Documentation**: How to use the parsers for future files

## Technical Notes
- Some files may be binary formats with proprietary encodings
- Look for patterns like timestamps, floating-point numbers, and measurement codes
- Cross-reference with converted files to validate parsing accuracy
- Consider endianness and data type sizes for binary formats

## Success Criteria
- Successfully parse all original meter files (.cfg and .msr)
- Extract meaningful electrical measurement data
- Create clean database format with proper timestamps and values
- Validate accuracy against converted reference files

Please start by examining the files in the current directory and provide an analysis of what we're working with.
