"""
Data Models for Meter Measurements

Pydantic-compatible dataclasses for storing parsed meter data.
Designed for FastAPI serialization and database storage.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Dict, Optional, Any
from enum import Enum
import json


class MeasurementType(str, Enum):
    """Enumeration of measurement types."""
    ENERGY = "ENERGY"
    POWER = "POWER"
    VOLTAGE = "VOLTAGE"
    CURRENT = "CURRENT"
    POWER_FACTOR = "POWER_FACTOR"
    FREQUENCY = "FREQUENCY"
    ANGLE = "ANGLE"
    DEMAND = "DEMAND"
    REACTIVE_ENERGY = "REACTIVE_ENERGY"
    APPARENT_POWER = "APPARENT_POWER"
    CONFIG = "CONFIG"
    DEVICE_ID = "DEVICE_ID"
    OTHER = "OTHER"


class Phase(str, Enum):
    """Enumeration of electrical phases."""
    L1 = "L1"
    L2 = "L2"
    L3 = "L3"
    L0 = "L0"  # Neutral
    TOTAL = "TOTAL"
    NONE = "NONE"


@dataclass
class Measurement:
    """
    Represents a single electrical measurement.

    Attributes:
        device_id: Device/meter identifier
        measurement_type: Type of measurement (ENERGY, VOLTAGE, etc.)
        timestamp: When measurement was taken
        phase: Which phase (L1, L2, L3, TOTAL, etc.)
        raw_value: Raw integer value from decoder
        value: Scaled final value
        unit: Unit of measurement (kWh, V, A, etc.)
        template_id: Which template this came from
        dlms_id: DLMS/COSEM address
        name_es: Spanish field name (for reference)
        description: Human-readable description
    """

    device_id: str
    measurement_type: MeasurementType
    timestamp: Optional[datetime] = None
    phase: Phase = Phase.NONE
    raw_value: int = 0
    value: float = 0.0
    unit: str = ""
    template_id: Optional[int] = None
    dlms_id: Optional[str] = None
    name_es: Optional[str] = None
    description: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        data = asdict(self)
        # Convert enums to strings
        data['measurement_type'] = self.measurement_type.value
        data['phase'] = self.phase.value
        # Convert datetime to ISO string
        if self.timestamp:
            data['timestamp'] = self.timestamp.isoformat()
        return data

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), default=str)

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'Measurement':
        """Create Measurement from dictionary."""
        # Convert string enums back to enum types
        if isinstance(data.get('measurement_type'), str):
            data['measurement_type'] = MeasurementType(data['measurement_type'])
        if isinstance(data.get('phase'), str):
            data['phase'] = Phase(data['phase'])
        # Convert ISO string to datetime
        if isinstance(data.get('timestamp'), str):
            data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return Measurement(**data)


@dataclass
class DeviceInfo:
    """
    Represents device/meter identification and configuration.

    Attributes:
        device_id: Device identifier
        serial_number: Serial number of meter
        model: Meter model (e.g., "Hexing HXF300")
        equipment_id: Equipment identifier
        logical_device_name: COSEM logical device name
        firmware_active: Active firmware identifier
        firmware_signature: Active firmware signature
        firmware_inactive: Inactive firmware identifier (if any)
        hardware_version: Hardware version
        battery_voltage: Current battery voltage
        temperature: Current temperature
        measurement_timestamp: When this info was collected
    """

    device_id: str
    serial_number: str
    model: Optional[str] = None
    equipment_id: Optional[str] = None
    logical_device_name: Optional[str] = None
    firmware_active: Optional[str] = None
    firmware_signature: Optional[str] = None
    firmware_inactive: Optional[str] = None
    hardware_version: Optional[str] = None
    battery_voltage: Optional[float] = None
    temperature: Optional[float] = None
    measurement_timestamp: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        if self.measurement_timestamp:
            data['measurement_timestamp'] = self.measurement_timestamp.isoformat()
        return data

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), default=str)


@dataclass
class TemplateInfo:
    """Information about a data template."""
    template_id: int
    template_uuid: str
    template_name: str
    item_count: int
    data_type: str


@dataclass
class MeasurementSet:
    """
    Collection of measurements from a single meter data extraction.

    Attributes:
        device_id: Device identifier
        serial_number: Serial number
        device_info: Device identification and config
        measurements: List of all measurements
        templates: Information about source templates
        extraction_timestamp: When extraction occurred
        file_source: Source file name
        total_items: Total items extracted
        error_count: Number of errors during extraction
        validation_status: Validation result
        metadata: Additional metadata
    """

    device_id: str
    serial_number: str
    device_info: Optional[DeviceInfo] = None
    measurements: List[Measurement] = field(default_factory=list)
    templates: List[TemplateInfo] = field(default_factory=list)
    extraction_timestamp: Optional[datetime] = None
    file_source: Optional[str] = None
    total_items: int = 0
    error_count: int = 0
    validation_status: str = "PENDING"  # PENDING, PASSED, FAILED, PARTIAL
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_measurement(self, measurement: Measurement) -> None:
        """Add a measurement to the set."""
        self.measurements.append(measurement)

    def get_measurements_by_type(self, meas_type: MeasurementType) -> List[Measurement]:
        """Get all measurements of a specific type."""
        return [m for m in self.measurements if m.measurement_type == meas_type]

    def get_measurements_by_phase(self, phase: Phase) -> List[Measurement]:
        """Get all measurements for a specific phase."""
        return [m for m in self.measurements if m.phase == phase]

    def get_by_type_and_phase(
        self,
        meas_type: MeasurementType,
        phase: Phase
    ) -> List[Measurement]:
        """Get measurements matching both type and phase."""
        return [
            m for m in self.measurements
            if m.measurement_type == meas_type and m.phase == phase
        ]

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'device_id': self.device_id,
            'serial_number': self.serial_number,
            'device_info': self.device_info.to_dict() if self.device_info else None,
            'measurements': [m.to_dict() for m in self.measurements],
            'templates': [asdict(t) for t in self.templates],
            'extraction_timestamp': self.extraction_timestamp.isoformat() if self.extraction_timestamp else None,
            'file_source': self.file_source,
            'total_items': self.total_items,
            'error_count': self.error_count,
            'validation_status': self.validation_status,
            'metadata': self.metadata,
        }

    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, default=str)

    def measurement_summary(self) -> Dict[str, int]:
        """Get count of measurements by type."""
        summary = {}
        for m in self.measurements:
            key = m.measurement_type.value
            summary[key] = summary.get(key, 0) + 1
        return summary

    def phase_summary(self) -> Dict[str, int]:
        """Get count of measurements by phase."""
        summary = {}
        for m in self.measurements:
            key = m.phase.value
            summary[key] = summary.get(key, 0) + 1
        return summary


@dataclass
class ValidationResult:
    """Result of comparing parsed vs reference data."""
    field_name: str
    parsed_value: Any
    expected_value: Any
    matched: bool
    difference: Optional[float] = None
    error_message: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class ValidationReport:
    """Comprehensive validation report."""
    total_comparisons: int = 0
    matched: int = 0
    failed: int = 0
    results: List[ValidationResult] = field(default_factory=list)
    timestamp: Optional[datetime] = None
    notes: Optional[str] = None

    @property
    def match_percentage(self) -> float:
        """Calculate percentage of matches."""
        if self.total_comparisons == 0:
            return 0.0
        return (self.matched / self.total_comparisons) * 100

    @property
    def status(self) -> str:
        """Get validation status."""
        if self.total_comparisons == 0:
            return "NO_DATA"
        if self.failed == 0:
            return "PASSED"
        if self.matched == 0:
            return "FAILED"
        return "PARTIAL"

    def add_result(self, result: ValidationResult) -> None:
        """Add a validation result."""
        self.results.append(result)
        self.total_comparisons += 1
        if result.matched:
            self.matched += 1
        else:
            self.failed += 1

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'total_comparisons': self.total_comparisons,
            'matched': self.matched,
            'failed': self.failed,
            'match_percentage': self.match_percentage,
            'status': self.status,
            'results': [r.to_dict() for r in self.results],
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'notes': self.notes,
        }

    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, default=str)

    def summary_string(self) -> str:
        """Get human-readable summary."""
        return (
            f"Validation Report:\n"
            f"  Total Comparisons: {self.total_comparisons}\n"
            f"  Matched: {self.matched}\n"
            f"  Failed: {self.failed}\n"
            f"  Match Percentage: {self.match_percentage:.2f}%\n"
            f"  Status: {self.status}\n"
        )
