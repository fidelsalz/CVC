#!/usr/bin/env python3
"""
Load Profile Extractor - Scaled Profiles with Dynamic Headers

Extracts load profile data from CFG files with proper measurement names,
scale factors, and units derived from Capture Objects metadata.

Usage:
    python extract_profiles.py <cfg_file> [--output-dir OUTPUT_DIR]
    python extract_profiles.py test/test1.cfg
    python extract_profiles.py test/test2.cfg --output-dir output/profiles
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
from src.dlms_address_mapper import DLMSAddressMapper


class LoadProfileExtractor:
    """Extract electrical load profiles with scaled values and proper headers."""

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
        self.mapper = DLMSAddressMapper()
        self.cfg_data: List[Dict] = []
        self.device_id = "UNKNOWN"
        self.serial_number = "UNKNOWN"

    def run(self) -> int:
        """
        Run profile extraction with scaling.

        Returns:
            0 if successful, 1 if error
        """
        print(f"\n{'='*70}")
        print(f"Load Profile Extractor - Scaled Profiles with Headers")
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
        print(f"Step 4: Exporting to CSV with scaled values...")
        self._export_profiles_to_csv_with_fallback(profile_records)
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

    def _extract_all_profiles(self) -> Dict[int, Tuple[List[Dict], List[str]]]:
        """
        Extract all load profiles (max 2 profiles per device).

        Returns:
            Dict with profile_num -> (records, headers)
        """
        profile_records = {}
        profile_num = 0
        max_profiles = 2  # Only extract first 2 load profiles

        # Find all ProfileGeneric templates
        for template_idx, template in enumerate(self.cfg_data):
            template_name = template.get('TemplateName', '')

            if self.PROFILE_TEMPLATE_PATTERN not in template_name:
                continue

            profile_num += 1

            # Stop after extracting 2 profiles
            if profile_num > max_profiles:
                break

            items = template.get('DataItems', [])

            # Find buffer and capture objects
            buffer_hex = None
            capture_objects_hex = None

            for item in items:
                item_id = item.get('ID', '')
                item_value = item.get('Value', '')

                # FF02 = Buffer
                if 'FF02' in item_id and item_value and len(item_value) > 1000:
                    buffer_hex = item_value

                # FF03 = Capture Objects
                if 'FF03' in item_id and item_value:
                    capture_objects_hex = item_value

            if not buffer_hex:
                print(f"  ⊗ Profile {profile_num} ({template_name}): No buffer found")
                continue

            # Parse capture objects to get measurement addresses
            print(f"  ◐ Profile {profile_num} ({template_name}): Extracting...")

            measurement_addresses = []
            if capture_objects_hex:
                measurement_addresses = self._parse_capture_objects(capture_objects_hex)

            if not measurement_addresses:
                print(f"    Warning: Could not parse Capture Objects, using generic headers")
                # Fallback to generic headers (will be Value_1, Value_2, etc.)

            # Filter out metadata fields (device_logical_name, serial_number) for buffer matching
            # These are in Capture Objects but don't produce values in the buffer
            data_only_addresses = [
                (addr, name, scale, unit) for addr, name, scale, unit in measurement_addresses
                if name not in ('device_logical_name', 'serial_number')
            ]

            # Extract buffer records
            try:
                records = self._decode_profile_buffer(buffer_hex, profile_num, data_only_addresses)
                if records:
                    print(f"  ✓ Profile {profile_num}: Extracted {len(records)} records")
                    profile_records[profile_num] = (records, measurement_addresses)
                else:
                    print(f"  ⊗ Profile {profile_num}: No valid records found")
            except Exception as e:
                print(f"  ✗ Profile {profile_num}: Extraction error: {str(e)}")

        return profile_records

    def _parse_capture_objects(self, capture_objects_hex: str) -> List[Tuple[str, str, float]]:
        """
        Parse Capture Objects to extract measurement addresses.

        Args:
            capture_objects_hex: DLMS-encoded capture objects

        Returns:
            List of (address_hex, measurement_name, scale_factor, unit)
        """
        addresses = []

        try:
            hex_bytes = bytes.fromhex(capture_objects_hex)
            pos = 0

            # Skip initial type/structure markers
            if pos < len(hex_bytes) and hex_bytes[pos] in (0x01, 0x02):
                pos += 1

            # Look for 09 06 pattern (octet string of length 6 - typical DLMS address)
            while pos < len(hex_bytes):
                if pos + 1 < len(hex_bytes) and hex_bytes[pos] == 0x09 and hex_bytes[pos+1] == 0x06:
                    # Found octet string of length 6
                    pos += 2
                    if pos + 6 <= len(hex_bytes):
                        address_bytes = hex_bytes[pos:pos+6]
                        address_hex = address_bytes.hex().upper()

                        # Get measurement info from address
                        meas_name, scale, unit = self.mapper.get_measurement_info(address_hex)

                        # Include ALL addresses (including timestamp variants)
                        # We'll filter them during CSV export
                        addresses.append((address_hex, meas_name, scale, unit))

                        pos += 6
                    else:
                        break
                else:
                    pos += 1

        except ValueError:
            pass

        return addresses

    def _decode_profile_buffer(
        self,
        buffer_hex: str,
        profile_num: int,
        measurement_addresses: List[Tuple[str, str, float, str]]
    ) -> List[Dict]:
        """
        Decode profile buffer with measurement addresses.

        Args:
            buffer_hex: Hex-encoded buffer
            profile_num: Profile number
            measurement_addresses: List of (address, name, scale, unit)

        Returns:
            List of decoded records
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

                        # Create record with scaled values
                        if len(values) >= 1:
                            record = {
                                'profile': profile_num,
                                'timestamp': ts,
                                'date': ts.date(),
                                'time': ts.time(),
                            }

                            # Add scaled values using measurement addresses (already filtered to data-only)
                            for val_idx, raw_val in enumerate(values):
                                if val_idx < len(measurement_addresses):
                                    addr, meas_name, scale, unit = measurement_addresses[val_idx]
                                    # Skip timestamp-related fields (they're handled separately)
                                    if 'timestamp' in meas_name.lower() or 'variant' in meas_name.lower():
                                        continue
                                    scaled_val = raw_val * scale
                                    record[meas_name] = scaled_val
                                else:
                                    # Fallback to generic names with default scale (1.0)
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

    def _export_profiles_to_csv_with_fallback(self, profile_records: Dict[int, Tuple[List[Dict], List[Tuple]]]) -> None:
        """Export profiles to CSV with fallback to generic headers for unmapped values."""
        for profile_num in sorted(profile_records.keys()):
            records, measurement_addresses = profile_records[profile_num]

            if not records:
                print(f"  ⊗ Profile {profile_num}: No data to export")
                continue

            csv_file = self.output_dir / f'{self.serial_number}_profile_{profile_num}.csv'

            try:
                # Find max number of values in any record
                max_values = 0
                for record in records:
                    # Count actual value keys (exclude timestamp, date, time, profile)
                    value_count = len([k for k in record.keys()
                                     if k not in ('timestamp', 'date', 'time', 'profile')])
                    max_values = max(max_values, value_count)

                # Build headers
                headers = ['Meter_ID', 'Timestamp']

                # Collect all actual field names that appear in records
                all_record_fields = set()
                for record in records:
                    for key in record.keys():
                        if key not in ('timestamp', 'date', 'time', 'profile'):
                            all_record_fields.add(key)

                # Add measurement headers (from Capture Objects, only data fields)
                mapped_headers = []
                if measurement_addresses:
                    for addr, meas_name, scale, unit in measurement_addresses:
                        # Skip device/serial metadata and timestamps
                        if meas_name in ('device_logical_name', 'serial_number'):
                            continue
                        if 'timestamp' in meas_name.lower() or 'variant' in meas_name.lower():
                            continue
                        # Add measurement headers in order (should all be in records)
                        header = f'{meas_name} ({unit})' if unit else meas_name
                        headers.append(header)
                        mapped_headers.append(meas_name)

                mapped_count = len(mapped_headers)

                # Add fallback generic headers for remaining unmapped values
                # We need to figure out how many generic values are needed
                generic_count = 0
                for record in records:
                    value_keys = [k for k in record.keys() if k.startswith('value_')]
                    generic_count = max(generic_count, len(value_keys))

                for i in range(generic_count):
                    headers.append(f'value_{i+1}')

                headers.append('Profile')

                # Write CSV
                with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=headers, restval='')
                    writer.writeheader()

                    for record in records:
                        row = {
                            'Meter_ID': self.serial_number,
                            'Timestamp': record['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                            'Profile': record['profile'],
                        }

                        # Add measurement values (skip timestamps and metadata)
                        if measurement_addresses:
                            for addr, meas_name, scale, unit in measurement_addresses:
                                # Skip device/serial metadata and timestamps
                                if meas_name in ('device_logical_name', 'serial_number'):
                                    continue
                                if 'timestamp' in meas_name.lower() or 'variant' in meas_name.lower():
                                    continue
                                # Only add if it's in the records
                                if meas_name in record:
                                    header = f'{meas_name} ({unit})' if unit else meas_name
                                    row[header] = f"{record[meas_name]:.4f}"

                        # Add generic values for unmapped positions
                        for i in range(mapped_count, max_values):
                            generic_key = f'value_{i+1}'
                            if generic_key in record:
                                row[generic_key] = f"{record[generic_key]:.6f}"

                        writer.writerow(row)

                print(f"  ✓ Profile {profile_num}: Exported {len(records)} records to {csv_file.name}")
                print(f"    Columns: {mapped_count} measurements + {generic_count} generic values")

            except Exception as e:
                print(f"  ✗ Profile {profile_num}: Export error: {str(e)}")

    def _export_profiles_to_csv(self, profile_records: Dict[int, Tuple[List[Dict], List[Tuple]]]) -> None:
        """Export profiles to CSV files with proper headers."""
        for profile_num in sorted(profile_records.keys()):
            records, measurement_addresses = profile_records[profile_num]

            if not records:
                print(f"  ⊗ Profile {profile_num}: No data to export")
                continue

            csv_file = self.output_dir / f'{self.serial_number}_profile_{profile_num}.csv'

            try:
                # Build headers
                headers = ['Timestamp', 'Date', 'Time']

                # Add measurement headers
                if measurement_addresses:
                    for addr, meas_name, scale, unit in measurement_addresses:
                        header = f'{meas_name}_{unit}' if unit else meas_name
                        headers.append(header)
                else:
                    # Fallback generic headers
                    for i in range(8):
                        headers.append(f'value_{i+1}')

                headers.append('Profile')

                # Write CSV
                with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=headers, restval='')
                    writer.writeheader()

                    for record in records:
                        row = {
                            'Timestamp': record['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                            'Date': record['date'],
                            'time': str(record['time']),
                            'Profile': record['profile'],
                        }

                        # Add measurement values
                        if measurement_addresses:
                            for addr, meas_name, scale, unit in measurement_addresses:
                                header = f'{meas_name}_{unit}' if unit else meas_name
                                if meas_name in record:
                                    row[header] = f"{record[meas_name]:.6f}"

                        writer.writerow(row)

                print(f"  ✓ Profile {profile_num}: Exported {len(records)} records to {csv_file.name}")

            except Exception as e:
                print(f"  ✗ Profile {profile_num}: Export error: {str(e)}")

    def _print_summary(self, profile_records: Dict[int, Tuple[List[Dict], List[Tuple]]]) -> None:
        """Print summary."""
        print(f"{'='*70}")
        print(f"PROFILE EXTRACTION SUMMARY")
        print(f"{'='*70}\n")

        print(f"Device: {self.serial_number}")
        print()

        if not profile_records:
            print(f"No profiles extracted")
            print()
            return

        for profile_num in sorted(profile_records.keys()):
            records, addresses = profile_records[profile_num]
            print(f"Profile {profile_num}:")
            if records:
                print(f"  Records Extracted: {len(records)}")
                print(f"  Date Range: {records[0]['timestamp'].date()} to {records[-1]['timestamp'].date()}")
                print(f"  Measurements: {len(addresses)} (auto-detected from Capture Objects)")
                print(f"  File: {self.serial_number}_profile_{profile_num}.csv")
            else:
                print(f"  Status: No data found")
            print()

        print(f"Output Directory: {self.output_dir}")
        print()


def main():
    """Main entry point with batch processing support."""
    import argparse
    import glob

    parser = argparse.ArgumentParser(
        description="Extract electrical load profiles with scaled values",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python extract_profiles.py test/test1.cfg
  python extract_profiles.py /path/to/directory/
  python extract_profiles.py test/test2.cfg --output-dir output/profiles
        """
    )

    parser.add_argument('cfg_path', help='Path to CFG file or directory containing CFG files')
    parser.add_argument('--output-dir', default=None, help='Output directory (default: output/ in cfg_path location)')

    args = parser.parse_args()

    # Convert to absolute path for consistency
    cfg_path = Path(args.cfg_path).resolve()

    # Determine if input is file or directory
    if cfg_path.is_file():
        # Single file processing
        output_dir = args.output_dir or str(cfg_path.parent / 'output')
        extractor = LoadProfileExtractor(str(cfg_path), output_dir)
        return extractor.run()

    elif cfg_path.is_dir():
        # Directory processing - find all CFG files
        cfg_files = sorted(cfg_path.glob('*.cfg'))

        if not cfg_files:
            print(f"\n✗ No CFG files found in: {cfg_path}")
            return 1

        # Ask for user confirmation
        print(f"\nFound {len(cfg_files)} CFG file(s) in: {cfg_path}")
        for i, f in enumerate(cfg_files, 1):
            print(f"  {i}. {f.name}")

        response = input(f"\nProcess all {len(cfg_files)} files? (y/n): ").strip().lower()

        if response != 'y':
            print("Cancelled.")
            return 0

        # Determine output directory
        output_dir = args.output_dir or str(cfg_path / 'output')

        # Process each CFG file
        print(f"\nOutput directory: {output_dir}\n")
        failed_files = []

        for cfg_file in cfg_files:
            print(f"\n{'='*70}")
            print(f"Processing: {cfg_file.name}")
            print(f"{'='*70}")

            try:
                extractor = LoadProfileExtractor(str(cfg_file), output_dir)
                result = extractor.run()
                if result != 0:
                    failed_files.append(cfg_file.name)
            except Exception as e:
                print(f"\n✗ Error processing {cfg_file.name}: {e}")
                failed_files.append(cfg_file.name)

        # Print final summary
        print(f"\n{'='*70}")
        print(f"BATCH PROCESSING COMPLETE")
        print(f"{'='*70}\n")
        print(f"Processed: {len(cfg_files) - len(failed_files)}/{len(cfg_files)} files")

        if failed_files:
            print(f"\nFailed files:")
            for f in failed_files:
                print(f"  ✗ {f}")
            return 1
        else:
            print("\n✓ All files processed successfully")
            return 0

    else:
        print(f"\n✗ Path not found: {cfg_path}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
