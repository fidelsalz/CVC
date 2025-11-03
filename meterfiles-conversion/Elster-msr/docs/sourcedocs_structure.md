# Project Information Structure

## Overview
This project contains sensor measurement data, database configurations, reports, and archived files organized for easy navigation and analysis.

## Folder Structure

### Root Level
```
POC/
├── data/                    # Main data container
├── Archives/                # Archived files
└── docs/                    # Documentation
```

### `data/` - Main Data Container

#### `data/Sensor_Readings/`
Raw sensor measurement files organized by device type and hardware platform.

**HXF300 Platform:**
- **Sensor_Readings/HXF300/A1800R/** - Measurement data from A1800R devices (65 files)
- **Sensor_Readings/HXF300/A3R/** - Measurement data from A3R devices (30 files)
- **Sensor_Readings/HXF300/Binary/** - Database configuration files in `.cfg` format (10 files)
  - **Naming pattern:** `[ID]_DB-CVC-HXF300_[YYYY_MM_DD_HH_MM_SS].cfg`
  - Contains timestamped database snapshots
- **Sensor_Readings/HXF300/Excel/** - Excel report exports in `.xlsx` format (10 files)
  - **Naming pattern:** `[ID]_Report_[YYYY_MM_DD_HH_MM_SS].xlsx`
  - Generated reports from database configurations

**Sensor files format:**
- `.msr` files with naming pattern: `[DEVICE] PV-[NUMBER] [LOCATION] [TIMESTAMP].msr`

#### `data/locations-symlinks/`
Location-based symlink index (55 location folders, including 9 from Excel reports)
- Symbolic links organized by business/location name
- **Format:** Folder names are sanitized location names (e.g., `AGRO_VICTORIA/`, `VALLE_PAMPA/`, `ASV/`, `DROKASA/`, `GREENVID/`)
- **Purpose:** Enables easy discovery and access to files by location without duplicating data
- **Report locations (9 entries):**
  - CARBAJAL (1 file)
  - DROKASA (2 files)
  - GRANJA_DANIELA (1 file)
  - GREENVID (1 file)
  - PAKING_AGROCASA (1 file)
  - PROSEMBRA (1 file)
  - PROTEIN_GROUP (1 file)
  - SANTA_MARTHA (1 file)
  - SAB_1463D (1 file)
- **Top sensor locations by file count:**
  - ASV (7 files)
  - AGRO_VICTORIA (6 files)
  - VALLE_PAMPA (5 files)
  - AGROVICTORIA (4 files)
  - FAMILY_FARMS (3 files)

### `Archives/`
Compressed archive file
- **ARCHIVOS PRUEBA.7z** - Source backup containing original Hexing (cfg) and Metercat (msr) folders

## File Statistics
- **Total sensor measurement files:** 100 (.msr)
- **Total configuration files:** 10 (.cfg)
- **Total report files:** 10 (.xlsx)
- **Total unique locations:** 55 (44 sensor + 9 report + 2 duplicates)
- **Original archive size:** 12 MB compressed (39.7 MB uncompressed)

## Folder Organization History
- **Oct 23, 2024:** Renamed `Database_Configurations` → `Binary` and `Reports` → `Excel`
- **Oct 23, 2024:** Moved both folders to `Sensor_Readings/HXF300/`
- **Oct 24, 2024:** Created report-based symlinks in `locations-symlinks` (10 symlinks across 9 locations)
- **Oct 24, 2024:** Moved `Sensor_Readings/` and `locations-symlinks/` into `data/` container
- **Symlink type:** Relative paths (survive folder movements together)

## Notes
- Files are organized without duplication; symlinks provide alternate access paths
- Original sensor files remain in their respective `Sensor_Readings` folders
- Report files accessible via both original path and location-based symlinks
- Archive contains original flat structure with only 2 folders (Hexing and Metercat)
- Both `data/Sensor_Readings` and `data/locations-symlinks` use relative symlink paths for portability
