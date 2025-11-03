"""
Timestamp Parser for DLMS/COSEM Date/Time Values

Parses Spanish-formatted timestamps from electrical meter data.
Format: YYYY-MM-DD,dd HH:MM:SS (includes day of week as two-digit)
"""

from datetime import datetime
from typing import Optional
import re


class TimestampParseError(Exception):
    """Exception raised for timestamp parsing errors."""
    pass


class TimestampParser:
    """
    Parser for DLMS timestamp format used in meter data.

    Format examples:
    - "2025-10-02,04 11:15:00" (October 2, Thursday, 11:15:00)
    - "2025-04-01 00:00:00" (April 1, 00:00:00)

    Day of week encoding (when present):
    - 01 = Monday
    - 02 = Tuesday
    - 03 = Wednesday
    - 04 = Thursday
    - 05 = Friday
    - 06 = Saturday
    - 07 = Sunday
    """

    # Pattern with day of week: YYYY-MM-DD,dd HH:MM:SS
    PATTERN_WITH_DOW = r'(\d{4})-(\d{2})-(\d{2}),(\d{2})\s+(\d{2}):(\d{2}):(\d{2})'

    # Pattern without day of week: YYYY-MM-DD HH:MM:SS
    PATTERN_WITHOUT_DOW = r'(\d{4})-(\d{2})-(\d{2})\s+(\d{2}):(\d{2}):(\d{2})'

    # Day of week names (Spanish)
    DOW_NAMES = {
        0: "Lunes",      # Monday
        1: "Martes",     # Tuesday
        2: "Miércoles",  # Wednesday
        3: "Jueves",     # Thursday
        4: "Viernes",    # Friday
        5: "Sábado",     # Saturday
        6: "Domingo",    # Sunday
    }

    @staticmethod
    def parse(timestamp_str: str) -> datetime:
        """
        Parse a timestamp string to datetime object.

        Args:
            timestamp_str: Timestamp string (with or without day of week)

        Returns:
            datetime object

        Raises:
            TimestampParseError: If timestamp format is invalid
        """
        if not timestamp_str:
            raise TimestampParseError("Empty timestamp string")

        # Try with day of week first
        match = re.match(TimestampParser.PATTERN_WITH_DOW, timestamp_str.strip())
        if match:
            year = int(match.group(1))
            month = int(match.group(2))
            day = int(match.group(3))
            hour = int(match.group(5))
            minute = int(match.group(6))
            second = int(match.group(7))
            # Group 4 is day of week (not used in datetime construction)

            try:
                return datetime(year, month, day, hour, minute, second)
            except ValueError as e:
                raise TimestampParseError(f"Invalid date/time values in '{timestamp_str}': {str(e)}")

        # Try without day of week
        match = re.match(TimestampParser.PATTERN_WITHOUT_DOW, timestamp_str.strip())
        if match:
            year = int(match.group(1))
            month = int(match.group(2))
            day = int(match.group(3))
            hour = int(match.group(4))
            minute = int(match.group(5))
            second = int(match.group(6))

            try:
                return datetime(year, month, day, hour, minute, second)
            except ValueError as e:
                raise TimestampParseError(f"Invalid date/time values in '{timestamp_str}': {str(e)}")

        raise TimestampParseError(f"Unrecognized timestamp format: '{timestamp_str}'")

    @staticmethod
    def parse_optional(timestamp_str: Optional[str]) -> Optional[datetime]:
        """
        Parse timestamp that might be None or empty.

        Args:
            timestamp_str: Timestamp string or None

        Returns:
            datetime object or None
        """
        if not timestamp_str:
            return None
        return TimestampParser.parse(timestamp_str)

    @staticmethod
    def extract_day_of_week(timestamp_str: str) -> Optional[int]:
        """
        Extract day of week code from timestamp.

        Args:
            timestamp_str: Timestamp string with day of week

        Returns:
            Day of week code (1-7) or None if not present

        Note:
        - 1 = Monday
        - 2 = Tuesday
        - etc.
        """
        match = re.match(TimestampParser.PATTERN_WITH_DOW, timestamp_str.strip())
        if match:
            return int(match.group(4))
        return None

    @staticmethod
    def get_day_name(dow_code: int) -> Optional[str]:
        """
        Get Spanish day name from day of week code.

        Args:
            dow_code: Day of week code (1-7, where 1=Monday)

        Returns:
            Spanish day name or None if invalid code
        """
        # Convert 1-7 to 0-6 for array indexing
        index = (dow_code - 1) % 7
        return TimestampParser.DOW_NAMES.get(index)

    @staticmethod
    def format_timestamp(dt: datetime, include_dow: bool = False) -> str:
        """
        Format datetime back to meter timestamp format.

        Args:
            dt: datetime object
            include_dow: Whether to include day of week code

        Returns:
            Formatted timestamp string
        """
        if include_dow:
            # Calculate day of week (0=Monday, 6=Sunday)
            dow = dt.weekday()
            dow_code = dow + 1  # Convert to 1-7
            return f"{dt.strftime('%Y-%m-%d,%d %H:%M:%S').replace(',%d', f',{dow_code:02d}')}"
        else:
            return dt.strftime('%Y-%m-%d %H:%M:%S')

    @staticmethod
    def is_valid_timestamp(timestamp_str: str) -> bool:
        """
        Check if string is a valid timestamp.

        Args:
            timestamp_str: String to check

        Returns:
            True if valid, False otherwise
        """
        try:
            TimestampParser.parse(timestamp_str)
            return True
        except TimestampParseError:
            return False

    @staticmethod
    def parse_hex_timestamp(hex_value: str) -> Optional[datetime]:
        """
        Attempt to parse DLMS-encoded timestamp from hex value.

        DLMS timestamps are typically encoded as:
        - Type 09 (string): "2025-10-02,04 11:15:00"

        Args:
            hex_value: Hex-encoded value

        Returns:
            Parsed datetime or None if parsing fails
        """
        # This would typically be decoded by DLMS decoder first
        # Then passed to parse()
        try:
            # Assume it's already been converted to string by DLMS decoder
            if isinstance(hex_value, str) and hex_value.startswith(('0', '1', '2')):
                return TimestampParser.parse(hex_value)
        except TimestampParseError:
            pass

        return None
