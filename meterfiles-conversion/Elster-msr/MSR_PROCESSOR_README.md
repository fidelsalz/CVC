# MSR Processor - Usage Guide

## Overview
Process Elster A3 Alpha MSR files and generate CSV outputs with configurable output types.

## Installation
```bash
# No external dependencies required beyond Python 3.6+
python3 msr_processor.py --help
```

## Usage

### Basic Usage
```bash
python3 msr_processor.py /path/to/msr/files
```

### With Custom Output Directory
```bash
python3 msr_processor.py /path/to/msr/files --output-dir /path/to/output
```

### Output Type Options

#### Type 1: Readings Only (Default)
Generates `filename.csv` with 15-minute interval readings
```bash
python3 msr_processor.py /path/to/msr/files --output-type 1
```

**Output format (wide):**
```
Meter_ID | Date | Time | Interval_Minutes | Active_Power_L1_kW | Active_Power_L2_kW | Reactive_Power_L1_kVAr | Reactive_Power_L2_kVAr
```

#### Type 2: Metadata Only
Generates `filename_metadata.csv` with one row per parameter per timestamp
```bash
python3 msr_processor.py /path/to/msr/files --output-type 2
```

**Output format (tall):**
```
Meter_ID | Date | Time | Parameter_Name | Value | Unit
```

Example:
```
"Unknown"	"11/01/24"	"09:26"	"Active_Power_L1"	"0.0"	"kW"
"Unknown"	"11/01/24"	"09:26"	"Active_Power_L2"	"2.801e-29"	"kW"
"Unknown"	"11/01/24"	"09:26"	"Reactive_Power_L1"	"2.351e-38"	"kVAr"
"Unknown"	"11/01/24"	"09:26"	"Reactive_Power_L2"	"6.696e-35"	"kVAr"
```

#### Type 3: Both Readings and Metadata
Generates both `filename.csv` and `filename_metadata.csv`
```bash
python3 msr_processor.py /path/to/msr/files --output-type 3
```

## Output Structure

### CSV Directory
```
input_directory/
├── *.msr (original binary files)
├── msr_processor.py
├── csv/
│   ├── filename1.csv (readings)
│   ├── filename1_metadata.csv (metadata, if type 2 or 3)
│   ├── filename2.csv
│   ├── filename2_metadata.csv
│   └── ...
└── MSR_PROCESSING_LOG.md (detailed log)
```

## Features

✓ **Proper Date/Time Handling**
  - Format: dd/mm/yy hh:mm
  - 15-minute intervals
  - Automatic day/month/year rollover (no 24:00 times)

✓ **Metadata Extraction**
  - Meter ID from header
  - Reading ID (8-digit code)
  - Timestamp from ddmmyyhhhmmss format

✓ **Tall Format Metadata**
  - One row per parameter per timestamp
  - Parameter names with units
  - Easy for database import/analysis

✓ **Processing Log**
  - Detailed success/error messages
  - Processing statistics
  - Markdown formatted

## Parameters Extracted

### Readings (Type 1)
- Active Power L1 (kW)
- Active Power L2 (kW)
- Reactive Power L1 (kVAr)
- Reactive Power L2 (kVAr)

### Metadata (Type 2)
Same 4 parameters as above, but in tall format:
- Parameter_Name: Active_Power_L1, Active_Power_L2, Reactive_Power_L1, Reactive_Power_L2
- Value: Float value from meter reading
- Unit: kW or kVAr

## Example Output

### test1.csv (Readings)
```
"Meter_ID"	"Date"	"Time"	"Interval_Minutes"	"Active_Power_L1_kW"	"Active_Power_L2_kW"	"Reactive_Power_L1_kVAr"	"Reactive_Power_L2_kVAr"
"Unknown"	"11/01/24"	"09:26"	"15"	"0.0"	"2.801e-29"	"2.351e-38"	"6.696e-35"
"Unknown"	"11/01/24"	"09:41"	"15"	"0.0"	"7.130e-21"	"7.006e-45"	"0.0"
```

### test1_metadata.csv (Metadata)
```
"Meter_ID"	"Date"	"Time"	"Parameter_Name"	"Value"	"Unit"
"Unknown"	"11/01/24"	"09:26"	"Active_Power_L1"	"0.0"	"kW"
"Unknown"	"11/01/24"	"09:26"	"Active_Power_L2"	"2.801e-29"	"kW"
"Unknown"	"11/01/24"	"09:26"	"Reactive_Power_L1"	"2.351e-38"	"kVAr"
"Unknown"	"11/01/24"	"09:26"	"Reactive_Power_L2"	"6.696e-35"	"kVAr"
"Unknown"	"11/01/24"	"09:41"	"Active_Power_L1"	"0.0"	"kW"
```

## Processing Statistics

For 25 MSR files:
- **Type 1 (Readings only):** ~98,500 records, ~11 MB
- **Type 2 (Metadata only):** ~394,000 rows, ~44 MB (4x readings due to tall format)
- **Type 3 (Both):** Combined output

## Notes

- CSV files use tab delimiter and quoted fields
- Dates are always in dd/mm/yy format
- Times are 24-hour format (hh:mm)
- 15-minute interval increments with automatic date rollover
- Processing log includes timestamp extraction details
