"""
CFG Parser Package for Electrical Meter Data

Modules:
- dlms_decoder: DLMS/COSEM data type decoder
- scale_factors: Scale factor application and management
- models: Data models for measurements and validation
- cfg_parser: Main CFG file parser
- timestamp_parser: Timestamp parsing and formatting
- validator: Validation against reference data
"""

from .dlms_decoder import DLMSDecoder, DLMSDecodeError
from .scale_factors import ScaleFactorManager, ScaleFactorError
from .cfg_parser import CFGParser, CFGParseError
from .timestamp_parser import TimestampParser, TimestampParseError
from .validator import CFGValidator, ValidatorError
from .models import (
    Measurement,
    MeasurementType,
    Phase,
    DeviceInfo,
    MeasurementSet,
    ValidationResult,
    ValidationReport,
)

__version__ = "1.0.0"
__author__ = "Claude Code"

__all__ = [
    "DLMSDecoder",
    "DLMSDecodeError",
    "ScaleFactorManager",
    "ScaleFactorError",
    "CFGParser",
    "CFGParseError",
    "TimestampParser",
    "TimestampParseError",
    "CFGValidator",
    "ValidatorError",
    "Measurement",
    "MeasurementType",
    "Phase",
    "DeviceInfo",
    "MeasurementSet",
    "ValidationResult",
    "ValidationReport",
]
