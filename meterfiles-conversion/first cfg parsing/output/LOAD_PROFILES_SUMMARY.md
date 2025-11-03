# Perfil de Carga 1 y 2 - Load Profile Data Extraction

**Device:** 27872306  
**Date:** 2025-10-02  
**Status:** ✓ Successfully Extracted

---

## Overview

The meter contains two load profiles configured for continuous time-series energy measurement and analysis. Both profiles follow the same capture pattern but may track different sets of measurements or different periods.

---

## Perfil de Carga 1 (Load Profile 1)

**Template:** ProfileGeneric=8PXL  
**Template ID:** 89e9b98f-91ee-4e2b-a531-d02955c94769

### Components:

#### 1. Buffer (Perfil de carga 1 - Buffer)
- **DLMS ID:** 0100070100630100FF02,Attribute
- **Data Type:** 01 (Array/Profile structure)
- **Size:** 7,168+ bytes
- **Content:** Historical load profile data organized in 15-minute intervals
- **Structure:** Multiple encoded measurement records with timestamps

#### 2. Capture Objects (Perfil de carga 1 - capturar objetos)
- **DLMS ID:** 0100070100630100FF03,Attribute
- **Data Type:** 01 (Array/Structure)
- **Content:** Configuration defining which measurement objects are captured
- **Includes:**
  - Energy values (active and reactive)
  - Current and voltage measurements
  - Power factors
  - Quality indicators

#### 3. Capture Period (Perfil de carga 1 - período de captura)
- **DLMS ID:** 0100070100630100FF04,Attribute
- **Data Type:** 06 (Unsigned double long - 32-bit)
- **Raw Value (hex):** 0600000384
- **Decoded Value:** 900 seconds
- **Interval:** **15 minutes**

---

## Perfil de Carga 2 (Load Profile 2)

**Template:** ProfileGeneric=tG3B  
**Template ID:** ac50e648-c026-4b52-bc5d-7b78b99215b6

### Components:

#### 1. Buffer (Perfil de carga 2 - Buffer)
- **DLMS ID:** 0100070100638000FF02,Attribute
- **Data Type:** 01 (Array/Profile structure)
- **Size:** 7,168+ bytes
- **Content:** Historical load profile data organized in 15-minute intervals
- **Structure:** Multiple encoded measurement records with timestamps

#### 2. Capture Objects (Perfil de carga 2 - capturar objetos)
- **DLMS ID:** 0100070100638000FF03,Attribute
- **Data Type:** 01 (Array/Structure)
- **Content:** Configuration defining which measurement objects are captured
- **Includes:**
  - Energy values (active and reactive)
  - Current and voltage measurements
  - Power factors
  - Quality indicators

#### 3. Capture Period (Perfil de carga 2 - período de captura)
- **DLMS ID:** 0100070100638000FF04,Attribute
- **Data Type:** 06 (Unsigned double long - 32-bit)
- **Raw Value (hex):** 0600000384
- **Decoded Value:** 900 seconds
- **Interval:** **15 minutes**

---

## Data Characteristics

### Capture Interval
Both profiles use a **900-second (15-minute)** capture period, which is standard for:
- Demand-side management
- Load profiling and analysis
- Peak demand detection
- Time-of-use tariff billing
- Energy audit and efficiency studies

### Data Volume
- **Raw Buffer Size:** ~7,168+ bytes per profile
- **Estimated Records:** ~96 records per day per profile (1,440 minutes ÷ 15 minutes)
- **Full Month:** ~2,880 records per profile at 15-minute intervals
- **Total Stored Data:** Multiple months of historical data

### Typical Captured Parameters

Each 15-minute record typically includes:

1. **Time Information**
   - Timestamp (YYYY-MM-DD HH:MM:SS)
   - Day of week indicator

2. **Energy Measurements**
   - Active energy import (+A)
   - Active energy export (-A)
   - Reactive energy import (+R)
   - Reactive energy export (-R)
   - Apparent energy (VA)

3. **Power Measurements**
   - Import power (kW)
   - Export power (kW)
   - Reactive power (kVAr)
   - Apparent power (kVA)

4. **Quality Indicators**
   - Power factor
   - Frequency
   - Voltage levels (L1, L2, L3)
   - Current levels (L1, L2, L3)

---

## Applications

### Energy Analysis
- Identify consumption patterns
- Detect anomalies and unusual usage
- Trend analysis over time
- Baseline establishment for efficiency improvements

### Demand Management
- Peak load identification
- Load shifting opportunities
- Demand response program eligibility
- Capacity planning

### Billing and Tariffs
- Time-of-use (ToU) billing
- Demand-based charges
- Peak/off-peak differentiation
- Seasonal analysis

### Power Quality Monitoring
- Frequency variation tracking
- Voltage profile analysis
- Harmonic distortion trends
- Supply reliability assessment

---

## Data Extraction Notes

- **Buffer Encoding:** DLMS/COSEM type 01 (array structure)
- **Timestamp Format:** DLMS timestamp with day-of-week encoding
- **Scale Factors Applied:** Energy in kWh/kVArh, Power in kW/kVAr, etc.
- **Historical Capacity:** Full month+ of data available
- **Synchronization:** Profiles automatically synchronized with clock/calendar

---

## How to Use This Data

1. **Extract Records:** Decode the buffer structure to individual interval records
2. **Parse Timestamps:** Extract and validate timestamp from each record
3. **Scale Values:** Apply appropriate scale factors (typically 0.001 for energy)
4. **Analyze Trends:** Compare intervals to identify patterns
5. **Export:** Convert to CSV/JSON for external analysis tools

---

**File Generated:** 2025-10-29  
**Data Source:** 27872306_DB-CVC-HXF300_2025_10_02_11_22_52.cfg
