"""
Scale Factors for Electrical Measurements

Applies scale factors and unit conversions to raw DLMS decoded values.
Loads configuration from JSON for extensibility.
"""

import json
from typing import Dict, Optional, Tuple
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP


class ScaleFactorError(Exception):
    """Exception raised for scale factor errors."""
    pass


class ScaleFactorManager:
    """
    Manages scale factors for converting raw meter values to final measurements.

    Scale factors are loaded from a JSON configuration file and provide:
    - Numeric scaling (multiplication factor)
    - Unit information
    - Measurement type classification
    """

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize scale factor manager.

        Args:
            config_path: Path to scale factors JSON config. If None, uses default config.
        """
        self.config_path = config_path
        self.scales: Dict[str, Dict] = {}
        self.measurement_types: Dict[str, str] = {}
        self._load_config()

    def _load_config(self) -> None:
        """Load scale factor configuration from JSON."""
        if self.config_path:
            config_file = Path(self.config_path)
        else:
            # Look for PHASE1_MAPPING_CONFIG.json in the project root
            config_file = Path(__file__).parent.parent / "PHASE1_MAPPING_CONFIG.json"

        if not config_file.exists():
            # Use hardcoded defaults if no config file found
            self._load_defaults()
            return

        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)

            if 'scale_factors' in config:
                self.scales = config['scale_factors']
                # Create reverse lookup by unit/type
                for scale_name, scale_info in self.scales.items():
                    self.measurement_types[scale_name] = scale_info.get('unit', '')
        except (json.JSONDecodeError, IOError) as e:
            raise ScaleFactorError(f"Failed to load config from {config_file}: {str(e)}")

    def _load_defaults(self) -> None:
        """Load default scale factors."""
        self.scales = {
            "ENERGY": {
                "unit": "kWh",
                "scale": 0.001,
                "description": "Active/Reactive energy - divide by 1000"
            },
            "POWER": {
                "unit": "kW",
                "scale": 0.001,
                "description": "Active/Reactive/Apparent power - divide by 1000"
            },
            "VOLTAGE": {
                "unit": "V",
                "scale": 0.1,
                "description": "Phase voltages - divide by 10"
            },
            "CURRENT": {
                "unit": "A",
                "scale": 1.0 / 1800.0,
                "description": "Phase currents - divide by 1800 (CT ratio related)"
            },
            "POWER_FACTOR": {
                "unit": "",
                "scale": 0.001,
                "description": "Power factor dimensionless - divide by 1000"
            },
            "FREQUENCY": {
                "unit": "Hz",
                "scale": 0.01,
                "description": "Network frequency - divide by 100"
            },
            "ANGLE": {
                "unit": "°",
                "scale": 1.0,
                "description": "Phase angles - no scaling"
            },
        }

    def get_scale(self, measurement_type: str) -> float:
        """
        Get scale factor for a measurement type.

        Args:
            measurement_type: Type identifier (e.g., "ENERGY", "VOLTAGE")

        Returns:
            Scale factor as float

        Raises:
            ScaleFactorError: If measurement type not found
        """
        measurement_type = measurement_type.upper()

        if measurement_type not in self.scales:
            raise ScaleFactorError(f"Unknown measurement type: {measurement_type}")

        return self.scales[measurement_type]['scale']

    def get_unit(self, measurement_type: str) -> str:
        """
        Get unit for a measurement type.

        Args:
            measurement_type: Type identifier (e.g., "ENERGY", "VOLTAGE")

        Returns:
            Unit string (e.g., "kWh", "V", "A")

        Raises:
            ScaleFactorError: If measurement type not found
        """
        measurement_type = measurement_type.upper()

        if measurement_type not in self.scales:
            raise ScaleFactorError(f"Unknown measurement type: {measurement_type}")

        return self.scales[measurement_type]['unit']

    def apply_scale(
        self,
        raw_value: int,
        measurement_type: str,
        precision: int = 4
    ) -> float:
        """
        Apply scale factor to a raw value.

        Args:
            raw_value: Raw integer value from DLMS decoder
            measurement_type: Type identifier (e.g., "ENERGY", "VOLTAGE")
            precision: Number of decimal places to round to (default 4)

        Returns:
            Scaled float value

        Raises:
            ScaleFactorError: If measurement type not found
        """
        measurement_type = measurement_type.upper()

        if measurement_type not in self.scales:
            raise ScaleFactorError(f"Unknown measurement type: {measurement_type}")

        scale = self.scales[measurement_type]['scale']

        # Use Decimal for precise calculation
        raw_decimal = Decimal(str(raw_value))
        scale_decimal = Decimal(str(scale))
        result = raw_decimal * scale_decimal

        # Round to specified precision
        if precision >= 0:
            quantizer = Decimal(10) ** -precision
            result = result.quantize(quantizer, rounding=ROUND_HALF_UP)

        return float(result)

    def scale_with_unit(
        self,
        raw_value: int,
        measurement_type: str,
        precision: int = 4
    ) -> Tuple[float, str]:
        """
        Apply scale factor and get unit together.

        Args:
            raw_value: Raw integer value
            measurement_type: Type identifier
            precision: Number of decimal places

        Returns:
            Tuple of (scaled_value, unit_string)

        Raises:
            ScaleFactorError: If measurement type not found
        """
        scaled = self.apply_scale(raw_value, measurement_type, precision)
        unit = self.get_unit(measurement_type)
        return scaled, unit

    def list_measurement_types(self) -> Dict[str, Dict]:
        """Get all available measurement types with their info."""
        return self.scales.copy()

    def detect_measurement_type(self, field_name: str) -> Optional[str]:
        """
        Attempt to detect measurement type from field name (Spanish meter labels).

        Args:
            field_name: Spanish field name from meter

        Returns:
            Detected measurement type or None

        Common patterns:
        - "Energía" → ENERGY
        - "Tensión" → VOLTAGE
        - "Corriente" → CURRENT
        - "Potencia" → POWER
        - "Factor de potencia" → POWER_FACTOR
        - "Frecuencia" → FREQUENCY
        - "Ángulo" → ANGLE
        """
        field_lower = field_name.lower()

        # Energy patterns
        if any(word in field_lower for word in ['energía', 'energia']):
            return "ENERGY"

        # Voltage patterns
        if any(word in field_lower for word in ['tensión', 'tension', 'voltaje']):
            return "VOLTAGE"

        # Current patterns
        if 'corriente' in field_lower:
            return "CURRENT"

        # Power patterns
        if 'potencia' in field_lower and 'factor' not in field_lower:
            return "POWER"

        # Power factor patterns
        if 'factor de potencia' in field_lower or 'factor de potencia' in field_lower:
            return "POWER_FACTOR"

        # Frequency patterns
        if any(word in field_lower for word in ['frecuencia', 'frequency']):
            return "FREQUENCY"

        # Angle patterns
        if any(word in field_lower for word in ['ángulo', 'angulo', 'fase']):
            return "ANGLE"

        return None
