"""
Data Models for Meter Reading Processing

This module defines the domain data structures used throughout the hexagon.
Models represent core business concepts: meter readings and their measurements.
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class PowerReading:
    """
    Represents a single power reading snapshot at a point in time.

    Attributes:
        sr: Sequence/row number (reading identifier in source)
        timestamp: Date and time when reading was taken
        profile: Status/profile information from the meter (e.g., "[A0]Reloj ajustado;Corriente cortada;")
        p_imported: Active power imported (kW or kVA, unit depends on meter)
        q_imported: Reactive power imported (kVAR)
        p_exported: Active power exported (kW or kVA, unit depends on meter)
        q_exported: Reactive power exported (kVAR)

    Example:
        >>> reading = PowerReading(
        ...     sr=1,
        ...     timestamp=datetime(2025, 9, 11, 16, 0, 0),
        ...     profile="[A0]Reloj ajustado;Corriente cortada;",
        ...     p_imported=0.0,
        ...     q_imported=0.0,
        ...     p_exported=0.0,
        ...     q_exported=0.0
        ... )
    """
    sr: int
    timestamp: datetime
    profile: str
    p_imported: float
    q_imported: float
    p_exported: float
    q_exported: float


@dataclass
class VIReadings:
    """
    Represents a single voltage and current reading snapshot at a point in time.

    Attributes:
        sr: Sequence/row number (reading identifier in source)
        timestamp: Date and time when reading was taken
        profile: Status/profile information from the meter (e.g., "[A0]Reloj ajustado;Corriente cortada;")
        v1: Phase 1 voltage (V)
        v2: Phase 2 voltage (V)
        v3: Phase 3 voltage (V)
        i: Total current (A)
        i1: Phase 1 current (A)
        i2: Phase 2 current (A)
        i3: Phase 3 current (A)
        fp: Power factor

    Example:
        >>> reading = VIReadings(
        ...     sr=1,
        ...     timestamp=datetime(2025, 9, 11, 16, 0, 0),
        ...     profile="[A0]Reloj ajustado;Corriente cortada;",
        ...     v1=224.3,
        ...     v2=0.0,
        ...     v3=0.0,
        ...     i=0.0,
        ...     i1=0.0,
        ...     i2=0.0,
        ...     i3=1.0,
        ...     fp=0.95
        ... )
    """
    sr: int
    timestamp: datetime
    profile: str
    v1: float
    v2: float
    v3: float
    i: float
    i1: float
    i2: float
    i3: float
    fp: float
