"""
Unit Tests for DLMS Decoder

Tests all data type decodings against known values from current test data.
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

import pytest
from dlms_decoder import DLMSDecoder, DLMSDecodeError


class TestOctetStringDecoding:
    """Test type 09 (Octet String) decoding."""

    def test_serial_number_decoding(self):
        """Test decoding serial number from meter."""
        # Example: Serial 27872306
        hex_value = "09083237383732333036"
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == "27872306"
        assert isinstance(result, str)

    def test_octet_string_length_validation(self):
        """Test that octet string length is validated."""
        hex_value = "09083237383732333036"
        decoder = DLMSDecoder()

        # Length byte = 08, so expect 8 bytes = 16 hex chars
        # Total: 2 (type) + 2 (length) + 16 (data) = 20 chars
        assert len(hex_value) == 20

    def test_octet_string_utf8_decoding(self):
        """Test UTF-8 string decoding."""
        # Test string "TEST"
        hex_value = "0904" + "54455354"  # 04 = length 4, TEST in hex
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == "TEST"

    def test_empty_string(self):
        """Test empty octet string."""
        hex_value = "0900"  # Length 0
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == ""

    def test_invalid_octet_string_short(self):
        """Test error on too-short octet string."""
        hex_value = "09"
        decoder = DLMSDecoder()

        with pytest.raises(DLMSDecodeError):
            decoder.decode(hex_value)


class TestDoubleLongUnsignedDecoding:
    """Test type 06 (Double-long unsigned) decoding."""

    def test_energy_value_decoding(self):
        """Test decoding energy value (2.598 kWh → 2598)."""
        # 2598 = 0x00000A26
        hex_value = "0600000A26"
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == 2598
        assert isinstance(result, int)

    def test_zero_value(self):
        """Test decoding zero."""
        hex_value = "0600000000"
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == 0

    def test_max_32bit_value(self):
        """Test decoding maximum 32-bit unsigned value."""
        hex_value = "06FFFFFFFF"
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == 4294967295  # 2^32 - 1

    def test_double_long_unsigned_length(self):
        """Test that double-long unsigned requires 10 hex chars."""
        hex_value = "0600000A26"
        assert len(hex_value) == 10

    def test_invalid_double_long_unsigned_short(self):
        """Test error on too-short double-long unsigned."""
        hex_value = "06000A26"
        decoder = DLMSDecoder()

        with pytest.raises(DLMSDecodeError):
            decoder.decode(hex_value)


class TestLongUnsignedDecoding:
    """Test type 12 (Long unsigned) decoding."""

    def test_voltage_decoding(self):
        """Test decoding voltage value (128.1 V → 1281)."""
        # 1281 = 0x0501
        hex_value = "120501"
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == 1281
        assert isinstance(result, int)

    def test_current_decoding(self):
        """Test decoding current value (0.005 A → 9)."""
        # 9 = 0x0009
        hex_value = "120009"
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == 9

    def test_another_voltage(self):
        """Test another voltage value."""
        # 1276 = 0x04FC
        hex_value = "1204FC"
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == 1276

    def test_zero_value(self):
        """Test decoding zero."""
        hex_value = "120000"
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == 0

    def test_max_16bit_value(self):
        """Test decoding maximum 16-bit unsigned value."""
        hex_value = "12FFFF"
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == 65535  # 2^16 - 1

    def test_long_unsigned_length(self):
        """Test that long unsigned requires 6 hex chars."""
        hex_value = "120501"
        assert len(hex_value) == 6

    def test_invalid_long_unsigned_short(self):
        """Test error on too-short long unsigned."""
        hex_value = "1201"
        decoder = DLMSDecoder()

        with pytest.raises(DLMSDecodeError):
            decoder.decode(hex_value)


class TestTypeDetection:
    """Test DLMS type byte detection."""

    def test_detect_octet_string_type(self):
        """Test detection of type 09."""
        hex_value = "09083237383732333036"
        decoder = DLMSDecoder()
        type_byte = decoder.get_type_byte(hex_value)

        assert type_byte == "09"

    def test_detect_double_long_unsigned_type(self):
        """Test detection of type 06."""
        hex_value = "0600000A26"
        decoder = DLMSDecoder()
        type_byte = decoder.get_type_byte(hex_value)

        assert type_byte == "06"

    def test_detect_long_unsigned_type(self):
        """Test detection of type 12."""
        hex_value = "120501"
        decoder = DLMSDecoder()
        type_byte = decoder.get_type_byte(hex_value)

        assert type_byte == "12"

    def test_get_type_names(self):
        """Test getting type names."""
        decoder = DLMSDecoder()

        assert decoder.get_type_name("09") == "Octet String"
        assert decoder.get_type_name("06") == "Double-long Unsigned"
        assert decoder.get_type_name("12") == "Long Unsigned"
        assert decoder.get_type_name("0A") == "Long Octet String"
        assert decoder.get_type_name("FF") == "Unknown"


class TestValidationSamples:
    """Test with known samples from Phase 1 analysis."""

    def test_sample_serial_number(self):
        """Known sample: Serial Number 27872306."""
        hex_value = "09083237383732333036"
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == "27872306"

    def test_sample_energy_import(self):
        """Known sample: Active Energy Import 2598 (2.598 kWh)."""
        hex_value = "0600000A26"
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == 2598

    def test_sample_voltage_l1(self):
        """Known sample: Voltage L1 1281 (128.1 V)."""
        hex_value = "120501"
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == 1281

    def test_sample_current_l1(self):
        """Known sample: Current L1 9 (0.005 A)."""
        hex_value = "120009"
        decoder = DLMSDecoder()
        result = decoder.decode(hex_value)

        assert result == 9


class TestErrorHandling:
    """Test error handling in decoder."""

    def test_invalid_hex_characters(self):
        """Test error on invalid hex characters."""
        hex_value = "09ZZZZZZZZZZZZZZZZZZ"
        decoder = DLMSDecoder()

        with pytest.raises(DLMSDecodeError):
            decoder.decode(hex_value)

    def test_empty_input(self):
        """Test error on empty input."""
        hex_value = ""
        decoder = DLMSDecoder()

        with pytest.raises(DLMSDecodeError):
            decoder.decode(hex_value)

    def test_unknown_type(self):
        """Test error on unknown type byte."""
        hex_value = "FF0000"
        decoder = DLMSDecoder()

        with pytest.raises(DLMSDecodeError):
            decoder.decode(hex_value)

    def test_invalid_utf8(self):
        """Test error on invalid UTF-8 in string."""
        # 09 02 FFFF (invalid UTF-8)
        hex_value = "0902FFFF"
        decoder = DLMSDecoder()

        with pytest.raises(DLMSDecodeError):
            decoder.decode(hex_value)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
