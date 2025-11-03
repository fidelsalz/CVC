"""
DLMS/COSEM Data Type Decoder

Handles decoding of DLMS/COSEM encoded values from electrical meter data.
Supports types: 09 (Octet String), 06 (Double-long Unsigned), 12 (Long Unsigned), 0A (Long Octet String)
"""

from typing import Union, Any
import struct


class DLMSDecodeError(Exception):
    """Exception raised for DLMS decoding errors."""
    pass


class DLMSDecoder:
    """
    DLMS/COSEM decoder for parsing encoded meter data values.

    Supported types:
    - 09: Octet String (variable length with length prefix)
    - 06: Double-long unsigned (32-bit big-endian integer)
    - 12: Long unsigned (16-bit big-endian integer)
    - 0A: Long octet string (longer variable length string)
    """

    # Data type mappings
    TYPE_OCTET_STRING = "09"
    TYPE_DOUBLE_LONG_UNSIGNED = "06"
    TYPE_LONG_UNSIGNED = "12"
    TYPE_LONG_OCTET_STRING = "0A"

    @staticmethod
    def decode(hex_value: str) -> Any:
        """
        Decode a DLMS/COSEM encoded value.

        Args:
            hex_value: Hexadecimal string of encoded value (e.g., "09083237383732333036")

        Returns:
            Decoded value (int, str, or bytes depending on type)

        Raises:
            DLMSDecodeError: If value cannot be decoded
        """
        if not hex_value or len(hex_value) < 2:
            raise DLMSDecodeError(f"Invalid hex value: {hex_value}")

        type_byte = hex_value[:2].upper()

        try:
            if type_byte == DLMSDecoder.TYPE_OCTET_STRING:
                return DLMSDecoder.decode_octet_string(hex_value)
            elif type_byte == DLMSDecoder.TYPE_DOUBLE_LONG_UNSIGNED:
                return DLMSDecoder.decode_double_long_unsigned(hex_value)
            elif type_byte == DLMSDecoder.TYPE_LONG_UNSIGNED:
                return DLMSDecoder.decode_long_unsigned(hex_value)
            elif type_byte == DLMSDecoder.TYPE_LONG_OCTET_STRING:
                return DLMSDecoder.decode_long_octet_string(hex_value)
            else:
                raise DLMSDecodeError(f"Unknown DLMS type: {type_byte}")
        except Exception as e:
            raise DLMSDecodeError(f"Failed to decode {hex_value}: {str(e)}")

    @staticmethod
    def decode_octet_string(hex_value: str) -> str:
        """
        Decode type 09 (Octet String).
        Format: 09 [length byte] [data...]

        Args:
            hex_value: Hex string starting with "09"

        Returns:
            Decoded UTF-8 string
        """
        if len(hex_value) < 4:
            raise DLMSDecodeError(f"Octet string too short: {hex_value}")

        # Extract length (next 2 hex chars = 1 byte)
        length = int(hex_value[2:4], 16)

        # Extract data (length * 2 hex chars = length bytes)
        data_hex = hex_value[4:4 + length * 2]

        if len(data_hex) != length * 2:
            raise DLMSDecodeError(
                f"Octet string length mismatch: expected {length * 2} chars, got {len(data_hex)}"
            )

        try:
            data_bytes = bytes.fromhex(data_hex)
            return data_bytes.decode('utf-8', errors='strict')
        except ValueError as e:
            raise DLMSDecodeError(f"Invalid hex in octet string: {str(e)}")
        except UnicodeDecodeError as e:
            raise DLMSDecodeError(f"Invalid UTF-8 in octet string: {str(e)}")

    @staticmethod
    def decode_double_long_unsigned(hex_value: str) -> int:
        """
        Decode type 06 (Double-long unsigned).
        Format: 06 [4 bytes big-endian]

        Args:
            hex_value: Hex string starting with "06"

        Returns:
            Unsigned 32-bit integer
        """
        if len(hex_value) < 10:
            raise DLMSDecodeError(f"Double-long unsigned too short: {hex_value}")

        # Extract 4-byte value (8 hex chars)
        value_hex = hex_value[2:10]

        try:
            # Big-endian unsigned integer (>I)
            value_bytes = bytes.fromhex(value_hex)
            value = struct.unpack('>I', value_bytes)[0]
            return value
        except ValueError as e:
            raise DLMSDecodeError(f"Invalid hex for double-long unsigned: {str(e)}")

    @staticmethod
    def decode_long_unsigned(hex_value: str) -> int:
        """
        Decode type 12 (Long unsigned).
        Format: 12 [2 bytes big-endian]

        Args:
            hex_value: Hex string starting with "12"

        Returns:
            Unsigned 16-bit integer
        """
        if len(hex_value) < 6:
            raise DLMSDecodeError(f"Long unsigned too short: {hex_value}")

        # Extract 2-byte value (4 hex chars)
        value_hex = hex_value[2:6]

        try:
            # Big-endian unsigned short (>H)
            value_bytes = bytes.fromhex(value_hex)
            value = struct.unpack('>H', value_bytes)[0]
            return value
        except ValueError as e:
            raise DLMSDecodeError(f"Invalid hex for long unsigned: {str(e)}")

    @staticmethod
    def decode_long_octet_string(hex_value: str) -> str:
        """
        Decode type 0A (Long octet string).
        Format: 0A [2-byte length big-endian] [data...]

        Args:
            hex_value: Hex string starting with "0A"

        Returns:
            Decoded UTF-8 string
        """
        if len(hex_value) < 6:
            raise DLMSDecodeError(f"Long octet string too short: {hex_value}")

        # Extract 2-byte length (4 hex chars)
        length_hex = hex_value[2:6]

        try:
            length_bytes = bytes.fromhex(length_hex)
            length = struct.unpack('>H', length_bytes)[0]
        except ValueError as e:
            raise DLMSDecodeError(f"Invalid length in long octet string: {str(e)}")

        # Extract data
        data_hex = hex_value[6:6 + length * 2]

        if len(data_hex) != length * 2:
            raise DLMSDecodeError(
                f"Long octet string length mismatch: expected {length * 2} chars, got {len(data_hex)}"
            )

        try:
            data_bytes = bytes.fromhex(data_hex)
            return data_bytes.decode('utf-8', errors='strict')
        except ValueError as e:
            raise DLMSDecodeError(f"Invalid hex in long octet string: {str(e)}")
        except UnicodeDecodeError as e:
            raise DLMSDecodeError(f"Invalid UTF-8 in long octet string: {str(e)}")

    @staticmethod
    def get_type_byte(hex_value: str) -> str:
        """Get the type byte from a DLMS encoded value."""
        if not hex_value or len(hex_value) < 2:
            return "00"
        return hex_value[:2].upper()

    @staticmethod
    def get_type_name(type_byte: str) -> str:
        """Get human-readable name for a DLMS type byte."""
        type_names = {
            "09": "Octet String",
            "06": "Double-long Unsigned",
            "12": "Long Unsigned",
            "0A": "Long Octet String",
        }
        return type_names.get(type_byte.upper(), "Unknown")
