#!/usr/bin/env python3
"""
Raw Load Profile Extractor - Extract profiles without scaling

Extracts load profile data from CFG files with generic headers and raw values
(no measurement name mapping or scaling applied).

Usage:
    python extract_rawprofiles.py <cfg_file> [--output-dir OUTPUT_DIR]
    python extract_rawprofiles.py test/test1.cfg
    python extract_rawprofiles.py test/test2.cfg --output-dir output/raw
"""

import sys
import json
import csv
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple, Any

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.dlms_decoder import DLMSDecoder, DLMSDecodeError


class RawLoadProfileExtractor:
    """Extract electrical load profiles with raw values and generic headers."""

    PROFILE_TEMPLATE_PATTERN = "ProfileGeneric="

    def __init__(self, cfg_file: str, output_dir: str = None):
        """
        Initialize extractor.

        Args:
            cfg_file: Path to CFG file
            output_dir: Output directory (default: ./output)
        """
        self.cfg_file = Path(cfg_file)
        self.output_dir = Path(output_dir or "output")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.decoder = DLMSDecoder()
        self.cfg_data: List[Dict] = []
        self.device_id = "UNKNOWN"
        self.serial_number = "UNKNOWN"

    def run(self) -> int:
        """
        Run profile extraction without scaling.

        Returns:
            0 if successful, 1 if error
        """
        print(f"\n{'='*70}")
        print(f"Raw Load Profile Extractor - No Scaling, Generic Headers")
        print(f"{'='*70}\n")

        print(f"Input:")
        print(f"  CFG File: {self.cfg_file}")
        print(f"  Output Dir: {self.output_dir}")
        print()

        # Validate input
        if not self.cfg_file.exists():
            print(f"✗ ERROR: CFG file not found: {self.cfg_file}")
            return 1

        # Load CFG
        print(f"Step 1: Loading CFG file...")
        if not self._load_cfg():
            return 1

        # Extract device info
        print(f"Step 2: Extracting device information...")
        self._extract_device_info()
        print(f"  ✓ Device ID: {self.device_id}")
        print(f"  ✓ Serial Number: {self.serial_number}")
        print()

        # Extract profiles
        print(f"Step 3: Extracting load profiles...")
        profile_records = self._extract_all_profiles()
        print()

        # Export results
        print(f"Step 4: Exporting to CSV with raw values...")
        self._export_profiles_to_csv(profile_records)
        print()

        # Print summary
        self._print_summary(profile_records)

        return 0

    def _load_cfg(self) -> bool:
        """Load CFG JSON file."""
        try:
            with open(self.cfg_file, 'r', encoding='utf-8') as f:
                self.cfg_data = json.load(f)
            print(f"  ✓ Loaded {len(self.cfg_data)} templates")
            return True
        except json.JSONDecodeError as e:
            print(f"  ✗ Invalid JSON: {str(e)}")
            return False
        except Exception as e:
            print(f"  ✗ Error: {str(e)}")
            return False

    def _extract_device_info(self) -> None:
        """Extract device identification."""
        for template in self.cfg_data:
            items = template.get('DataItems', [])
            for item in items:
                name = item.get('Name', '').lower()
                value = item.get('Value', '')

                if 'número de serie' in name or 'serial' in name:
                    try:
                        decoded = self.decoder.decode(value)
                        if isinstance(decoded, str):
                            self.serial_number = decoded
                            self.device_id = decoded
                    except DLMSDecodeError:
                        pass

    def _extract_all_profiles(self) -> Dict[int, Tuple[List[Dict], int]]:
        """
        Extract all load profiles.

        Returns:
            Dict with profile_num -> (records, num_values)
        """
        profile_records = {}
        profile_num = 0

        # Find all ProfileGeneric templates
        for template_idx, template in enumerate(self.cfg_data):
            template_name = template.get('TemplateName', '')

            if self.PROFILE_TEMPLATE_PATTERN not in template_name:
                continue

            profile_num += 1
            items = template.get('DataItems', [])

            # Find buffer
            buffer_hex = None

            for item in items:
                item_id = item.get('ID', '')
                item_value = item.get('Value', '')

                # FF02 = Buffer
                if 'FF02' in item_id and item_value and len(item_value) > 1000:
                    buffer_hex = item_value
                    break

            if not buffer_hex:
                print(f"  ⊗ Profile {profile_num} ({template_name}): No buffer found")
                continue

            print(f"  ◐ Profile {profile_num} ({template_name}): Extracting...")

            # Extract buffer records
            try:
                records = self._decode_profile_buffer(buffer_hex, profile_num)
                if records:
                    print(f"  ✓ Profile {profile_num}: Extracted {len(records)} records")
                    num_values = max(len([k for k in r.keys() if k.startswith('value_')]) for r in records) if records else 0
                    profile_records[profile_num] = (records, num_values)
                else:
                    print(f"  ⊗ Profile {profile_num}: No valid records found")
            except Exception as e:
                print(f"  ✗ Profile {profile_num}: Extraction error: {str(e)}")

        return profile_records

    def _decode_profile_buffer(self, buffer_hex: str, profile_num: int) -> List[Dict]:
        """
        Decode profile buffer with raw values.

        Args:
            buffer_hex: Hex-encoded buffer
            profile_num: Profile number

        Returns:
            List of decoded records with raw values
        """
        records = []

        try:
            hex_bytes = bytes.fromhex(buffer_hex)
            pos = 0

            # Skip initial structure wrapper
            while pos < len(hex_bytes):
                # Find next 09 0C pattern (timestamp marker)
                if pos + 1 < len(hex_bytes) and hex_bytes[pos] == 0x09 and hex_bytes[pos+1] == 0x0c:
                    # Found timestamp marker
                    pos += 2

                    # Check if we have 12 bytes for timestamp
                    if pos + 12 > len(hex_bytes):
                        break

                    # Extract timestamp (12 bytes)
                    ts_bytes = hex_bytes[pos:pos+12]
                    ts = self._parse_dlms_timestamp(ts_bytes)
                    pos += 12

                    if ts:
                        # Extract values
                        values = []
                        skip_mode = True

                        max_attempts = 100
                        attempts = 0

                        while attempts < max_attempts and len(values) < 8:
                            attempts += 1

                            if pos + 2 > len(hex_bytes):
                                break

                            # Check if we've hit next record
                            if hex_bytes[pos] == 0x09 and pos + 1 < len(hex_bytes) and hex_bytes[pos+1] == 0x0c:
                                break

                            # Parse value
                            if hex_bytes[pos] == 0x06 and pos + 5 <= len(hex_bytes):
                                skip_mode = False
                                pos += 1
                                val_bytes = hex_bytes[pos:pos+4]
                                if len(val_bytes) == 4:
                                    val = int.from_bytes(val_bytes, 'big')
                                    values.append(val)
                                    pos += 4
                                else:
                                    break

                            elif hex_bytes[pos] == 0x12 and pos + 3 <= len(hex_bytes):
                                skip_mode = False
                                pos += 1
                                val_bytes = hex_bytes[pos:pos+2]
                                if len(val_bytes) == 2:
                                    val = int.from_bytes(val_bytes, 'big')
                                    values.append(val)
                                    pos += 2
                                else:
                                    break

                            elif hex_bytes[pos] == 0x09:
                                pos += 1
                                if pos < len(hex_bytes):
                                    str_len = hex_bytes[pos]
                                    pos += 1
                                    if str_len > 0 and pos + str_len <= len(hex_bytes):
                                        pos += str_len

                            elif hex_bytes[pos] in (0x02, 0x01, 0x11, 0x2c, 0x0f, 0x10, 0x1e, 0x1d):
                                if skip_mode:
                                    # Haven't found values yet, skip these marker bytes
                                    pos += 1
                                    if hex_bytes[pos-1] == 0x01:
                                        if pos < len(hex_bytes) and hex_bytes[pos] >= 0x80:
                                            length_bytes = hex_bytes[pos] & 0x7f
                                            pos += 1 + length_bytes
                                else:
                                    # We've found values - break here (record end)
                                    break

                            else:
                                pos += 1

                        # Create record with raw values
                        if len(values) >= 1:
                            record = {
                                'profile': profile_num,
                                'timestamp': ts,
                                'date': ts.date(),
                                'time': ts.time(),
                            }

                            # Add raw values with generic names
                            for val_idx, raw_val in enumerate(values):
                                record[f'value_{val_idx+1}'] = float(raw_val)

                            records.append(record)

                else:
                    pos += 1

        except (ValueError, IndexError):
            pass

        return records

    def _parse_dlms_timestamp(self, ts_bytes: bytes) -> datetime:
        """Parse DLMS timestamp bytes."""
        try:
            if len(ts_bytes) < 7:
                return None

            year = int.from_bytes(ts_bytes[0:2], 'big')
            month = ts_bytes[2]
            day = ts_bytes[3]
            hour = ts_bytes[5]
            minute = ts_bytes[6]
            second = ts_bytes[7] if len(ts_bytes) > 7 else 0

            if not (1970 <= year <= 2100 and 1 <= month <= 12 and 1 <= day <= 31):
                return None
            if not (0 <= hour <= 23 and 0 <= minute <= 59 and 0 <= second <= 59):
                return None

            return datetime(year, month, day, hour, minute, second)
        except (IndexError, ValueError, OverflowError):
            return None

    def _export_profiles_to_csv(self, profile_records: Dict[int, Tuple[List[Dict], int]]) -> None:
        """Export profiles to CSV with raw values and generic headers."""
        for profile_num in sorted(profile_records.keys()):
            records, num_values = profile_records[profile_num]

            if not records:
                print(f"  ⊗ Profile {profile_num}: No data to export")
                continue

            csv_file = self.output_dir / f'load_profile_{profile_num}_{self.serial_number}_raw.csv'

            try:
                # Build headers with generic names
                headers = ['Timestamp', 'Date', 'Time']
                for i in range(num_values):
                    headers.append(f'Value_{i+1}_Raw')
                headers.append('Profile')

                # Write CSV
                with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=headers, restval='')
                    writer.writeheader()

                    for record in records:
                        row = {
                            'Timestamp': record['timestamp'].isoformat(),
                            'Date': record['date'],
                            'Time': str(record['time']),
                            'Profile': record['profile'],
                        }

                        # Add raw values
                        for i in range(num_values):
                            value_key = f'value_{i+1}'
                            header_key = f'Value_{i+1}_Raw'
                            if value_key in record:
                                row[header_key] = f"{record[value_key]:.0f}"

                        writer.writerow(row)

                print(f"  ✓ Profile {profile_num}: Exported {len(records)} records to {csv_file.name}")

            except Exception as e:
                print(f"  ✗ Profile {profile_num}: Export error: {str(e)}")


    def _print_summary(self, profile_records: Dict[int, Tuple[List[Dict], int]]) -> None:
        """Print summary."""
        print(f"{'='*70}")
        print(f"RAW PROFILE EXTRACTION SUMMARY")
        print(f"{'='*70}\n")

        print(f"Device: {self.serial_number}")
        print()

        if not profile_records:
            print(f"No profiles extracted")
            print()
            return

        for profile_num in sorted(profile_records.keys()):
            records, num_values = profile_records[profile_num]
            print(f"Profile {profile_num}:")
            if records:
                print(f"  Records Extracted: {len(records)}")
                print(f"  Date Range: {records[0]['timestamp'].date()} to {records[-1]['timestamp'].date()}")
                print(f"  Values per Record: {num_values} (raw, no scaling applied)")
                print(f"  File: load_profile_{profile_num}_{self.serial_number}_raw.csv")
            else:
                print(f"  Status: No data found")
            print()

        print(f"Output Directory: {self.output_dir}")
        print()


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Extract electrical load profiles with raw values",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python extract_rawprofiles.py test/test1.cfg
  python extract_rawprofiles.py test/test2.cfg --output-dir output/raw
        """
    )

    parser.add_argument('cfg_file', help='Path to CFG file')
    parser.add_argument('--output-dir', default='output', help='Output directory')

    args = parser.parse_args()

    extractor = RawLoadProfileExtractor(args.cfg_file, args.output_dir)
    return extractor.run()


if __name__ == '__main__':
    sys.exit(main())
