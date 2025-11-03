"""
CFG Parser for Hexing Electrical Meter Data

Main parser for .cfg files containing DLMS/COSEM encoded meter data.
Integrates DLMS decoder, scale factors, and data extraction.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

from .dlms_decoder import DLMSDecoder, DLMSDecodeError
from .scale_factors import ScaleFactorManager, ScaleFactorError
from .timestamp_parser import TimestampParser, TimestampParseError
from .models import (
    Measurement, MeasurementType, Phase, DeviceInfo, MeasurementSet, TemplateInfo
)


class CFGParseError(Exception):
    """Exception raised for CFG parsing errors."""
    pass


class CFGParser:
    """
    Parser for Hexing HXF300 electrical meter .cfg files.

    Handles:
    - Loading JSON CFG data
    - Decoding DLMS/COSEM values
    - Applying scale factors
    - Extracting measurements
    - Managing device information
    """

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize CFG parser.

        Args:
            config_path: Path to scale factors config JSON (optional)
        """
        self.dlms_decoder = DLMSDecoder()
        self.scale_manager = ScaleFactorManager(config_path)
        self.timestamp_parser = TimestampParser()

        self.cfg_data: List[Dict] = []
        self.current_file: Optional[str] = None
        self.decode_errors: List[Dict] = []
        self.scale_errors: List[Dict] = []

    def parse_file(self, cfg_file_path: str) -> MeasurementSet:
        """
        Parse a complete CFG file.

        Args:
            cfg_file_path: Path to .cfg file

        Returns:
            MeasurementSet with all extracted measurements

        Raises:
            CFGParseError: If file cannot be parsed
        """
        cfg_path = Path(cfg_file_path)

        if not cfg_path.exists():
            raise CFGParseError(f"CFG file not found: {cfg_file_path}")

        self.current_file = str(cfg_path)
        self.decode_errors = []
        self.scale_errors = []

        # Load JSON
        try:
            with open(cfg_path, 'r', encoding='utf-8') as f:
                self.cfg_data = json.load(f)
        except json.JSONDecodeError as e:
            raise CFGParseError(f"Invalid JSON in CFG file: {str(e)}")
        except IOError as e:
            raise CFGParseError(f"Cannot read CFG file: {str(e)}")

        if not isinstance(self.cfg_data, list):
            raise CFGParseError("CFG file must contain a JSON array")

        # Extract measurements
        device_info = self._extract_device_info()
        measurements = self._extract_all_measurements()
        templates = self._extract_template_info()

        # Create measurement set
        result = MeasurementSet(
            device_id=device_info.device_id if device_info else "UNKNOWN",
            serial_number=device_info.serial_number if device_info else "UNKNOWN",
            device_info=device_info,
            measurements=measurements,
            templates=templates,
            extraction_timestamp=datetime.now(),
            file_source=cfg_path.name,
            total_items=sum(len(t.get('DataItems', [])) for t in self.cfg_data),
            error_count=len(self.decode_errors) + len(self.scale_errors),
            validation_status="EXTRACTED",
        )

        return result

    def _extract_device_info(self) -> Optional[DeviceInfo]:
        """
        Extract device identification information.

        Returns:
            DeviceInfo object with identification data
        """
        info = {
            'device_id': 'UNKNOWN',
            'serial_number': 'UNKNOWN',
        }

        # Look for device identification in templates
        for template in self.cfg_data:
            items = template.get('DataItems', [])
            for item in items:
                name = item.get('Name', '').lower()
                value = item.get('Value', '')

                # Serial number
                if 'número de serie' in name or 'serial' in name:
                    try:
                        decoded = self.dlms_decoder.decode(value)
                        if isinstance(decoded, str):
                            info['serial_number'] = decoded
                            info['device_id'] = decoded
                    except DLMSDecodeError:
                        pass

                # Firmware
                if 'firmware activo' in name and 'identificador' in name:
                    try:
                        info['firmware_active'] = self.dlms_decoder.decode(value)
                    except DLMSDecodeError:
                        pass

                # Hardware version
                if 'hardware' in name:
                    try:
                        info['hardware_version'] = self.dlms_decoder.decode(value)
                    except DLMSDecodeError:
                        pass

        return DeviceInfo(**info)

    def _extract_all_measurements(self) -> List[Measurement]:
        """
        Extract all measurements from all templates.

        Returns:
            List of Measurement objects
        """
        measurements = []

        for template_idx, template in enumerate(self.cfg_data):
            template_name = template.get('TemplateName', f'Unknown_{template_idx}')
            items = template.get('DataItems', [])

            for item_idx, item in enumerate(items):
                measurement = self._extract_measurement(
                    template_idx, template_name, item, item_idx
                )
                if measurement:
                    measurements.append(measurement)

        return measurements

    def _extract_measurement(
        self,
        template_idx: int,
        template_name: str,
        item: Dict[str, Any],
        item_idx: int
    ) -> Optional[Measurement]:
        """
        Extract a single measurement from an item.

        Args:
            template_idx: Index of template
            template_name: Name of template
            item: Data item dictionary
            item_idx: Index within template

        Returns:
            Measurement object or None if extraction failed
        """
        try:
            item_id = item.get('ID', '')
            name_es = item.get('Name', '')
            value_hex = item.get('Value', '')

            # Decode DLMS value
            try:
                raw_value = self.dlms_decoder.decode(value_hex)
            except DLMSDecodeError as e:
                self.decode_errors.append({
                    'template': template_name,
                    'item': name_es,
                    'error': str(e)
                })
                return None

            # Handle different value types
            if isinstance(raw_value, str):
                # String value - typically device IDs, firmware, etc.
                return Measurement(
                    device_id='27872306',  # TODO: Extract properly
                    measurement_type=MeasurementType.DEVICE_ID,
                    phase=Phase.NONE,
                    raw_value=0,
                    value=0.0,
                    unit="",
                    template_id=template_idx,
                    dlms_id=item_id,
                    name_es=name_es,
                    description=raw_value,
                )
            else:
                # Numeric value - apply scale factors
                measurement_type = self._detect_measurement_type(name_es)

                try:
                    scaled_value = self.scale_manager.apply_scale(
                        raw_value, measurement_type
                    )
                    unit = self.scale_manager.get_unit(measurement_type)
                except ScaleFactorError:
                    # Try to detect type from name if default fails
                    detected = self.scale_manager.detect_measurement_type(name_es)
                    if detected:
                        scaled_value = self.scale_manager.apply_scale(raw_value, detected)
                        unit = self.scale_manager.get_unit(detected)
                        measurement_type = detected
                    else:
                        scaled_value = float(raw_value)
                        unit = ""
                        measurement_type = "OTHER"

                # Extract phase information
                phase = self._extract_phase(name_es)

                return Measurement(
                    device_id='27872306',  # TODO: Extract properly
                    measurement_type=MeasurementType(measurement_type) if isinstance(measurement_type, str) else measurement_type,
                    timestamp=None,  # TODO: Extract from separate timestamp template
                    phase=phase,
                    raw_value=raw_value,
                    value=scaled_value,
                    unit=unit,
                    template_id=template_idx,
                    dlms_id=item_id,
                    name_es=name_es,
                )

        except Exception as e:
            self.decode_errors.append({
                'template': template_name,
                'item': item.get('Name', 'Unknown'),
                'error': f"Unexpected error: {str(e)}"
            })
            return None

    def _detect_measurement_type(self, field_name: str) -> str:
        """
        Detect measurement type from field name.

        Args:
            field_name: Spanish field name

        Returns:
            Measurement type string
        """
        # Try automatic detection first
        detected = self.scale_manager.detect_measurement_type(field_name)
        if detected:
            return detected

        # Fallback manual patterns
        field_lower = field_name.lower()

        if 'energía' in field_lower or 'energia' in field_lower:
            return "ENERGY"
        elif 'reactiva' in field_lower:
            return "REACTIVE_ENERGY"
        elif 'tensión' in field_lower or 'tension' in field_lower or 'voltaje' in field_lower:
            return "VOLTAGE"
        elif 'corriente' in field_lower:
            return "CURRENT"
        elif 'potencia' in field_lower and 'factor' not in field_lower:
            return "POWER"
        elif 'factor de potencia' in field_lower:
            return "POWER_FACTOR"
        elif 'frecuencia' in field_lower or 'frequency' in field_lower:
            return "FREQUENCY"
        elif 'ángulo' in field_lower or 'angulo' in field_lower or 'fase' in field_lower:
            return "ANGLE"
        elif 'demanda' in field_lower or 'demand' in field_lower:
            return "DEMAND"

        return "OTHER"

    def _extract_phase(self, field_name: str) -> Phase:
        """
        Extract phase information from field name.

        Args:
            field_name: Field name (may contain phase info)

        Returns:
            Phase enum value
        """
        field_lower = field_name.lower()

        if '(l1' in field_lower or 'l1' in field_lower:
            return Phase.L1
        elif '(l2' in field_lower or 'l2' in field_lower:
            return Phase.L2
        elif '(l3' in field_lower or 'l3' in field_lower:
            return Phase.L3
        elif '(l0' in field_lower or '(neutral' in field_lower:
            return Phase.L0
        elif 'total' in field_lower or 'import' in field_lower:
            return Phase.TOTAL

        return Phase.NONE

    def _extract_template_info(self) -> List[TemplateInfo]:
        """
        Extract information about all templates.

        Returns:
            List of TemplateInfo objects
        """
        templates = []

        for idx, template in enumerate(self.cfg_data):
            items = template.get('DataItems', [])
            template_name = template.get('TemplateName', f'Unknown_{idx}')
            template_uuid = template.get('TemplateID', '')

            # Try to detect template type
            if 'General' in template_name:
                data_type = 'GENERAL'
            elif 'Register' in template_name:
                data_type = 'REGISTER'
            elif 'Demand' in template_name:
                data_type = 'DEMAND_REGISTER'
            elif 'Clock' in template_name:
                data_type = 'CLOCK'
            elif 'Profile' in template_name:
                data_type = 'PROFILE'
            elif 'Calendar' in template_name:
                data_type = 'CALENDAR'
            else:
                data_type = 'OTHER'

            templates.append(TemplateInfo(
                template_id=idx,
                template_uuid=template_uuid,
                template_name=template_name,
                item_count=len(items),
                data_type=data_type,
            ))

        return templates

    def get_error_summary(self) -> Dict[str, int]:
        """Get summary of errors encountered."""
        return {
            'decode_errors': len(self.decode_errors),
            'scale_errors': len(self.scale_errors),
            'total_errors': len(self.decode_errors) + len(self.scale_errors),
        }

    def print_error_summary(self) -> None:
        """Print error summary to console."""
        summary = self.get_error_summary()
        print(f"\nError Summary:")
        print(f"  Decode Errors: {summary['decode_errors']}")
        print(f"  Scale Errors: {summary['scale_errors']}")
        print(f"  Total Errors: {summary['total_errors']}")

        if self.decode_errors:
            print(f"\nDecode Errors (first 5):")
            for error in self.decode_errors[:5]:
                print(f"  - {error['template']}: {error['item'][:50]}")
