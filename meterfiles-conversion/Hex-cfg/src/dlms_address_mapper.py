"""
DLMS Address Mapper - Map DLMS addresses to measurement types and units

Maps hexadecimal DLMS/COSEM addresses to human-readable measurement names,
scale factors, and units for proper data interpretation.
"""

from typing import Dict, Tuple, Optional


class DLMSAddressMapper:
    """Maps DLMS addresses to measurement metadata."""

    # Known DLMS address mappings (6-byte hex format: CCIIIIAA or CCIIIIAAVV)
    # C = Class, I = Instance (2 bytes), A = Attribute (1-2 bytes), V = Variant
    ADDRESS_MAPPING = {
        # Device/Clock identifiers (Class 0x00, 0x01)
        '000001': ('device_logical_name', 1.0, ''),
        '0000600A': ('serial_number', 1.0, ''),
        '0000600A01FF': ('serial_number', 1.0, ''),

        # Power measurements (Class 0x01, Instance 0x0001-0x0004, Attribute 0x1900)
        '0100011900': ('Imported Active Power', 0.0001, 'kw'),
        '0100011900FF': ('Imported Active Power', 0.0001, 'kw'),
        '0100021900': ('Exported Active Power', 0.0001, 'kw'),
        '0100021900FF': ('Exported Active Power', 0.0001, 'kw'),
        '0100031900': ('Imported Reactive Power', 0.0001, 'kvar'),
        '0100031900FF': ('Imported Reactive Power', 0.0001, 'kvar'),
        '0100041900': ('Exported Reactive Power', 0.0001, 'kvar'),
        '0100041900FF': ('Exported Reactive Power', 0.0001, 'kvar'),

        # Voltage measurements (Class 0x01 / 0x03, Instance 0x0020, 0x0034, 0x0048)
        '0100201900': ('V-L1', 0.1, ''),
        '0100201900FF': ('V-L1', 0.1, ''),
        '0100341900': ('V-L2', 0.1, ''),
        '0100341900FF': ('V-L2', 0.1, ''),
        '0100481900': ('V-L3', 0.1, ''),
        '0100481900FF': ('V-L3', 0.1, ''),
        '01002019': ('V-L1', 0.1, ''),
        '01003419': ('V-L2', 0.1, ''),
        '01004819': ('V-L3', 0.1, ''),

        # Current measurements (Class 0x01 / 0x03, Instance 0x001F, 0x0033, 0x0047)
        '01001F1900': ('I-L1', 0.001, ''),
        '01001F1900FF': ('I-L1', 0.001, ''),
        '0100331900': ('I-L2', 0.001, ''),
        '0100331900FF': ('I-L2', 0.001, ''),
        '0100471900': ('I-L3', 0.001, ''),
        '0100471900FF': ('I-L3', 0.001, ''),
        '01001F19': ('I-L1', 0.001, ''),
        '0100331': ('I-L2', 0.001, ''),
        '0100471': ('I-L3', 0.001, ''),

        # Power factor (Class 0x01 / 0x03, Instance 0x000D)
        '01000D1900': ('power factor', 0.001, ''),
        '01000D1900FF': ('power factor', 0.001, ''),
        '01000D19': ('power factor', 0.001, ''),

        # Energy registers (Class 0x03, Instance 0x0001+)
        '030001': ('active_energy_import', 0.001, 'kWh'),
        '030003': ('reactive_energy_import', 0.001, 'kvarh'),
        '030002': ('active_power_export', 0.001, 'kW'),
        '030004': ('apparent_power', 0.001, 'kVA'),
    }

    # Pattern-based mapping for common DLMS classes
    CLASS_PATTERNS = {
        0x00: ('data', 1.0, ''),  # Data object
        0x01: ('clock', 1.0, ''),  # Clock
        0x03: ('register', 0.001, ''),  # Register (energy)
        0x04: ('extended_register', 0.001, ''),  # Extended register (demand)
        0x05: ('demand_register', 0.001, ''),  # Demand register
        0x07: ('profile', 1.0, ''),  # Profile
    }

    @staticmethod
    def parse_dlms_address(address_hex: str) -> Tuple[int, int, int]:
        """
        Parse DLMS address into components.

        Args:
            address_hex: 6-byte hex address (e.g., '030001XXXX')

        Returns:
            Tuple of (class_id, instance, attribute)
        """
        try:
            if len(address_hex) < 6:
                return None, None, None

            class_id = int(address_hex[0:2], 16)
            instance = int(address_hex[2:6], 16)
            attribute = int(address_hex[6:8], 16) if len(address_hex) >= 8 else 0

            return class_id, instance, attribute
        except ValueError:
            return None, None, None

    @staticmethod
    def get_measurement_info(address_hex: str) -> Tuple[str, float, str]:
        """
        Get measurement name, scale factor, and unit for DLMS address.

        Args:
            address_hex: DLMS address in hex (6+ bytes)

        Returns:
            Tuple of (measurement_name, scale_factor, unit)
        """
        if not address_hex:
            return ('unknown', 1.0, '')

        # Normalize address (uppercase, remove spaces)
        address_hex = address_hex.replace(' ', '').upper()

        # Try exact match first
        if address_hex in DLMSAddressMapper.ADDRESS_MAPPING:
            return DLMSAddressMapper.ADDRESS_MAPPING[address_hex]

        # Try pattern matching (first 4 bytes + wildcards)
        for pattern, mapping in DLMSAddressMapper.ADDRESS_MAPPING.items():
            if DLMSAddressMapper._match_pattern(address_hex, pattern):
                return mapping

        # Fallback to class-based mapping
        class_id, instance, attribute = DLMSAddressMapper.parse_dlms_address(address_hex)

        if class_id is not None:
            if class_id in DLMSAddressMapper.CLASS_PATTERNS:
                base_name, scale, unit = DLMSAddressMapper.CLASS_PATTERNS[class_id]
                # Add instance/attribute for uniqueness
                name = f'{base_name}_{instance:04x}_{attribute:02x}'
                return (name, scale, unit)

        # Ultimate fallback
        return ('value', 1.0, '')

    @staticmethod
    def _match_pattern(address: str, pattern: str) -> bool:
        """
        Match address against pattern (with X as wildcard).

        Args:
            address: Actual address hex
            pattern: Pattern with possible X wildcards

        Returns:
            True if address matches pattern
        """
        if len(address) < len(pattern):
            return False

        for i, (a_char, p_char) in enumerate(zip(address, pattern)):
            if p_char != 'X' and a_char != p_char:
                return False

        return True

    @staticmethod
    def build_header(address_hex: str) -> str:
        """
        Build a CSV header name for this address.

        Args:
            address_hex: DLMS address

        Returns:
            Header string (e.g., 'Energy_kWh', 'Voltage_L1_V')
        """
        name, scale, unit = DLMSAddressMapper.get_measurement_info(address_hex)

        if unit:
            return f'{name}_{unit}'
        else:
            return name
