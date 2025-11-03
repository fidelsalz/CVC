# Meter Data Hexagon Specialist Agent

## Domain Responsibility
Time-series meter measurements processing and analytics.

## Architecture Context
Hexagon dedicated to operational data from meters - consumption, power quality, measurements.

## Core Domain Concepts

### Data Types
- Energy consumption readings
- Power quality metrics
- Load profiles
- Temporal aggregation

### Business Logic
- Data validation and cleansing
- Unit conversion and normalization
- Statistical analysis
- Trend detection
- Anomaly identification

## Technical Implementation

### Database Strategy
- Time-series database (InfluxDB/TimescaleDB)
- Optimized for high-write throughput
- Time-range query efficiency
- Data retention policies

### Hexagon Structure