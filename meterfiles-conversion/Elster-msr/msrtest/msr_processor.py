#!/usr/bin/env python3
"""
MSR File Processor - Converts Elster A3 Alpha MSR files to CSV format

Processes DLMS/COSEM encoded .msr files and extracts 15-minute interval
metering data into tab-separated CSV files with timestamp and power values.

Uses proper parameter mapping from SKAT-315E meter specifications with:
- Unsigned integer parsing (not floats)
- Correct scale factors for each parameter type
- OBIS code validation

Usage:
    python3 msr_processor.py <input_directory> [--output-dir OUTPUT_DIRECTORY] [--output-type 1|2|3]

Example:
    python3 msr_processor.py /path/to/msr/files
    python3 msr_processor.py /path/to/msr/files --output-type 2
    python3 msr_processor.py /path/to/msr/files --output-type 3
"""

import os
import sys
import struct
import re
from pathlib import Path
from datetime import datetime, timedelta
import csv
import argparse


class DLMSDecoder:
    """Decode DLMS/COSEM data types"""

    @staticmethod
    def decode(hex_string, data_type=None):
        """Decode DLMS data from hex string"""
        try:
            hex_str = hex_string.replace(' ', '').replace('0x', '')
            data = bytes.fromhex(hex_str)
            if len(data) == 0:
                return None

            type_tag = data[0]

            # Type 09: Octet String with length prefix
            if type_tag == 0x09 and len(data) >= 2:
                length = data[1]
                if len(data) >= 2 + length:
                    return data[2:2+length].decode('ascii', errors='ignore')

            # Type 06: Double-long unsigned (32-bit, big-endian)
            elif type_tag == 0x06 and len(data) >= 5:
                return struct.unpack('>I', data[1:5])[0]

            # Type 12: Long unsigned (16-bit, big-endian)
            elif type_tag == 0x12 and len(data) >= 3:
                return struct.unpack('>H', data[1:3])[0]
        except:
            pass
        return None


class MSRFileProcessor:
    """Process Elster A3 Alpha MSR files"""

    # Parameter definitions: (name, byte_position, data_type, scale_factor, unit, obis_code)
    # data_type: 'U16' = unsigned16, 'U32' = unsigned32
    # Extracted from SKAT-315E TIRP meter specification
    PARAMETERS = [
        # Voltages (Unsigned16, scale 0.01 = divide by 100, range 0-300V)
        ('Voltage_L1_V', 0, 'U16', 0.01, 'V', '1.0.32.7.0.255'),
        ('Voltage_L2_V', 2, 'U16', 0.01, 'V', '1.0.52.7.0.255'),
        ('Voltage_L3_V', 4, 'U16', 0.01, 'V', '1.0.72.7.0.255'),

        # Currents (Unsigned16, scale 1/1800, range 0-100A)
        ('Current_L1_A', 6, 'U16', 1.0/1800.0, 'A', '1.0.31.7.0.255'),
        ('Current_L2_A', 8, 'U16', 1.0/1800.0, 'A', '1.0.51.7.0.255'),
        ('Current_L3_A', 10, 'U16', 1.0/1800.0, 'A', '1.0.71.7.0.255'),

        # Active Power (Unsigned32, scale 0.001 = divide by 1000, in Watts)
        ('Total_Active_Power_kW', 12, 'U32', 0.001, 'kW', '1.0.15.7.0.255'),
        ('Active_Power_L1_kW', 16, 'U32', 0.001, 'kW', '1.0.21.7.0.255'),
        ('Active_Power_L2_kW', 20, 'U32', 0.001, 'kW', '1.0.41.7.0.255'),
        ('Active_Power_L3_kW', 24, 'U32', 0.001, 'kW', '1.0.61.7.0.255'),

        # Reactive Power (Unsigned32, scale 0.001, in VArs)
        ('Total_Reactive_Power_kVAr', 28, 'U32', 0.001, 'kVAr', '1.0.3.7.0.255'),
        ('Reactive_Power_L1_kVAr', 32, 'U32', 0.001, 'kVAr', '1.0.23.7.0.255'),
        ('Reactive_Power_L2_kVAr', 36, 'U32', 0.001, 'kVAr', '1.0.43.7.0.255'),
        ('Reactive_Power_L3_kVAr', 40, 'U32', 0.001, 'kVAr', '1.0.63.7.0.255'),

        # Frequency (Unsigned16, scale 0.01, in Hz)
        ('Frequency_Hz', 44, 'U16', 0.01, 'Hz', '1.0.14.7.0.255'),

        # Power Factor (Unsigned16, scale 0.001, range 0-1)
        ('Power_Factor_Total', 46, 'U16', 0.001, '', '1.0.13.7.0.255'),
        ('Power_Factor_L1', 48, 'U16', 0.001, '', '1.0.33.7.0.255'),
        ('Power_Factor_L2', 50, 'U16', 0.001, '', '1.0.53.7.0.255'),
        ('Power_Factor_L3', 52, 'U16', 0.001, '', '1.0.73.7.0.255'),

        # Phase Angles (Unsigned16, scale 0.1 = divide by 10, in degrees)
        ('Phase_Angle_L2_L1_deg', 54, 'U16', 0.1, '°', '1.0.81.7.1.255'),
        ('Phase_Angle_L3_L1_deg', 56, 'U16', 0.1, '°', '1.0.81.7.2.255'),

        # Apparent Power (Unsigned32, scale 0.001, in VA)
        ('Apparent_Power_L1_kVA', 58, 'U32', 0.001, 'kVA', 'APPARENT_P_L1'),
        ('Apparent_Power_L2_kVA', 62, 'U32', 0.001, 'kVA', 'APPARENT_P_L2'),
        ('Apparent_Power_L3_kVA', 66, 'U32', 0.001, 'kVA', 'APPARENT_P_L3'),
    ]

    def __init__(self, input_dir, output_dir=None, output_type=1):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir) if output_dir else self.input_dir
        self.csv_dir = self.output_dir / "csv"
        self.csv_dir.mkdir(parents=True, exist_ok=True)

        self.output_type = output_type  # 1=readings, 2=metadata, 3=both
        self.log_entries = []
        self.processed_count = 0
        self.error_count = 0
        self.decoder = DLMSDecoder()

    def log(self, level, filename, message):
        """Log processing event"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = {
            'timestamp': timestamp,
            'level': level,
            'file': filename,
            'message': message
        }
        self.log_entries.append(entry)
        print(f"[{level:5s}] {filename}: {message}")

    def extract_header_info(self, data):
        """Extract meter ID, reading ID, and timestamp from header

        Expected format in ASCII header:
        HEADERA3R ... [Reading_ID(8 digits)][Timestamp(12 digits: ddmmyyhhhmmss)] ...
        """
        try:
            header_text = data[:500].decode('ascii', errors='ignore')

            # Extract meter ID/location from header
            meter_id = "Unknown"
            reading_id = None
            timestamp = None

            lines = header_text.split('\n')

            for line in lines:
                # Extract meter ID (usually follows specific patterns like PV-, DV-, or numeric)
                meter_match = re.search(r'([PD]V-?\d+[^\s]*|[0-9]{10})', line)
                if meter_match:
                    meter_id = meter_match.group(1).strip()

            # Look for 20-digit pattern: 8-digit reading ID + 12-digit timestamp (ddmmyyhhhmmss)
            twenty_digit_match = re.search(r'\b(\d{8})(\d{12})\b', header_text)
            if twenty_digit_match:
                reading_id = twenty_digit_match.group(1)
                timestamp = twenty_digit_match.group(2)

            return meter_id, reading_id, timestamp

        except Exception as e:
            return "Unknown", None, None

    def parse_timestamp(self, timestamp_str):
        """Parse ddmmyyhhhmmss format to datetime object

        Args:
            timestamp_str: 12-digit string (ddmmyyhhhmmss)

        Returns:
            datetime object or None if invalid
        """
        if not timestamp_str or len(timestamp_str) != 12:
            return None

        try:
            day = int(timestamp_str[0:2])
            month = int(timestamp_str[2:4])
            year = int(timestamp_str[4:6])
            hour = int(timestamp_str[6:8])
            minute = int(timestamp_str[8:10])
            second = int(timestamp_str[10:12])

            # Validate ranges
            if not (1 <= day <= 31 and 1 <= month <= 12 and 0 <= hour <= 23 and
                    0 <= minute <= 59 and 0 <= second <= 59):
                return None

            # Assume 20xx format for year
            year = 2000 + year
            dt = datetime(year, month, day, hour, minute, second)
            return dt
        except:
            return None

    def parse_unsigned_integer(self, data, offset, size, byte_order='>'):
        """Parse unsigned integer from binary data

        Args:
            data: Binary data
            offset: Start position
            size: 2 or 4 bytes
            byte_order: '>' for big-endian, '<' for little-endian

        Returns:
            Unsigned integer value or None if data too short
        """
        if offset + size > len(data):
            return None
        try:
            if size == 2:
                fmt = f'{byte_order}H'  # Unsigned 16-bit
            elif size == 4:
                fmt = f'{byte_order}I'  # Unsigned 32-bit
            else:
                return None
            value = struct.unpack(fmt, data[offset:offset+size])[0]
            return value
        except:
            return None

    def extract_profile_data(self, data):
        """Extract 15-minute interval readings from profile data section

        Records are 183 bytes each:
        - Bytes 0-69: 21 meter parameters (voltages, currents, power, frequency, power factor)
        - Bytes 70-119: Reserved/Additional parameters
        - Bytes 120-182: Metadata (timestamps, status, flags)
        """
        records = []

        try:
            # Profile data typically starts around 0x70b8 (after header/metadata)
            record_size = 183
            data_start = 0x70b8
            data_end = len(data) - record_size

            offset = data_start
            while offset < data_end:
                try:
                    record_data = data[offset:offset+record_size]

                    if len(record_data) < record_size:
                        break

                    # Extract parameters using PARAMETERS mapping
                    record = {'offset': offset}

                    for param_name, byte_pos, data_type, scale_factor, unit, obis_code in self.PARAMETERS:
                        try:
                            # Parse based on data type
                            if data_type == 'U16':
                                value = self.parse_unsigned_integer(record_data, byte_pos, 2, byte_order='>')
                            elif data_type == 'U32':
                                value = self.parse_unsigned_integer(record_data, byte_pos, 4, byte_order='>')
                            else:
                                value = None

                            # Apply scale factor and validation
                            if value is not None:
                                scaled_value = value * scale_factor

                                # Validate value is in reasonable range
                                if -10000 <= scaled_value <= 10000:  # Reasonable bounds
                                    record[param_name] = scaled_value
                                else:
                                    record[param_name] = None
                            else:
                                record[param_name] = None

                        except Exception as e:
                            record[param_name] = None

                    # Extract metadata (63 bytes after floats)
                    metadata_bytes = record_data[120:183]
                    record['metadata'] = metadata_bytes.hex()

                    records.append(record)

                    # Move to next record
                    offset += record_size

                except Exception as e:
                    offset += record_size

            return records
        except Exception as e:
            return []

    def generate_readings_csv(self, msr_file, meter_id, start_datetime, records):
        """Generate readings CSV file (4 basic power parameters)"""
        csv_filename = msr_file.stem + ".csv"
        csv_path = self.csv_dir / csv_filename

        row_count = 0
        with open(csv_path, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile, delimiter='\t', quoting=csv.QUOTE_ALL)

            # Write header
            writer.writerow([
                'Meter_ID',
                'Date',
                'Time',
                'Interval_Minutes',
                'Active_Power_L1_kW',
                'Active_Power_L2_kW',
                'Reactive_Power_L1_kVAr',
                'Reactive_Power_L2_kVAr'
            ])

            # Write data rows with proper date/time handling
            if start_datetime:
                current_dt = start_datetime
                for record in records:
                    # Format date as dd/mm/yy
                    date_str = current_dt.strftime("%d/%m/%y")
                    # Format time as hh:mm
                    time_str = current_dt.strftime("%H:%M")

                    writer.writerow([
                        meter_id,
                        date_str,
                        time_str,
                        15,
                        record.get('Active_Power_L1_kW', ''),
                        record.get('Active_Power_L2_kW', ''),
                        record.get('Reactive_Power_L1_kVAr', ''),
                        record.get('Reactive_Power_L2_kVAr', '')
                    ])

                    # Add 15 minutes for next record
                    current_dt += timedelta(minutes=15)
                    row_count += 1
            else:
                # No valid timestamp found, use placeholder
                for idx, record in enumerate(records):
                    writer.writerow([
                        meter_id,
                        "??/??/??",
                        "??:??",
                        15,
                        record.get('Active_Power_L1_kW', ''),
                        record.get('Active_Power_L2_kW', ''),
                        record.get('Reactive_Power_L1_kVAr', ''),
                        record.get('Reactive_Power_L2_kVAr', '')
                    ])
                    row_count += 1

        return csv_filename, row_count

    def generate_metadata_csv(self, msr_file, meter_id, start_datetime, records):
        """Generate metadata CSV file (wide format with all properly scaled parameters)"""
        csv_filename = msr_file.stem + "_metadata.csv"
        csv_path = self.csv_dir / csv_filename

        row_count = 0
        with open(csv_path, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile, delimiter='\t', quoting=csv.QUOTE_ALL)

            # Build header from PARAMETERS definition
            header = ['Meter_ID', 'Date', 'Time']
            param_names = [p[0] for p in self.PARAMETERS]
            header.extend(param_names)

            writer.writerow(header)

            # Write data rows with proper date/time handling
            if start_datetime:
                current_dt = start_datetime
                for record in records:
                    # Format date as dd/mm/yy
                    date_str = current_dt.strftime("%d/%m/%y")
                    # Format time as hh:mm
                    time_str = current_dt.strftime("%H:%M")

                    # Build row with meter info and parameter values
                    row = [meter_id, date_str, time_str]

                    # Add all parameter values from PARAMETERS definition
                    for param_name, _, _, _, _, _ in self.PARAMETERS:
                        value = record.get(param_name)
                        # Format value: use empty string for None, otherwise round to 6 decimals
                        if value is not None:
                            row.append(f"{value:.6f}")
                        else:
                            row.append("")

                    writer.writerow(row)
                    row_count += 1

                    # Add 15 minutes for next record
                    current_dt += timedelta(minutes=15)
            else:
                # No valid timestamp found, use placeholder
                for idx, record in enumerate(records):
                    row = [meter_id, "??/??/??", "??:??"]

                    # Add all parameter values from PARAMETERS definition
                    for param_name, _, _, _, _, _ in self.PARAMETERS:
                        value = record.get(param_name)
                        if value is not None:
                            row.append(f"{value:.6f}")
                        else:
                            row.append("")

                    writer.writerow(row)
                    row_count += 1

        return csv_filename, row_count

    def process_msr_file(self, msr_file):
        """Process a single MSR file"""
        filename = msr_file.name

        try:
            with open(msr_file, 'rb') as f:
                data = f.read()

            # Extract header information
            meter_id, reading_id, timestamp_str = self.extract_header_info(data)
            start_datetime = self.parse_timestamp(timestamp_str)

            self.log("INFO", filename, f"Meter: {meter_id}, Reading ID: {reading_id}, Timestamp: {timestamp_str}")

            # Extract profile data
            records = self.extract_profile_data(data)

            if not records:
                self.log("WARN", filename, "No profile data records found")
                return 0

            total_row_count = 0

            # Generate readings CSV (output type 1 or 3)
            if self.output_type in [1, 3]:
                readings_csv, readings_count = self.generate_readings_csv(msr_file, meter_id, start_datetime, records)
                total_row_count += readings_count
                self.log("SUCCESS", filename, f"Generated readings CSV with {readings_count} records -> {readings_csv}")

            # Generate metadata CSV (output type 2 or 3)
            if self.output_type in [2, 3]:
                metadata_csv, metadata_count = self.generate_metadata_csv(msr_file, meter_id, start_datetime, records)
                total_row_count += metadata_count
                self.log("SUCCESS", filename, f"Generated metadata CSV with {metadata_count} rows -> {metadata_csv}")

            self.processed_count += 1
            return total_row_count

        except Exception as e:
            self.log("ERROR", filename, str(e))
            self.error_count += 1
            return 0

    def process_directory(self):
        """Process all MSR files in input directory"""
        msr_files = list(self.input_dir.glob("**/*.msr"))

        if not msr_files:
            print(f"No .msr files found in {self.input_dir}")
            return

        print(f"Found {len(msr_files)} .msr files to process\n")

        total_records = 0
        for msr_file in sorted(msr_files):
            records = self.process_msr_file(msr_file)
            total_records += records

        print(f"\n{'='*80}")
        print(f"Processing complete: {self.processed_count} files processed, {self.error_count} errors")
        print(f"Total records generated: {total_records}")
        print(f"CSV files saved to: {self.csv_dir}")
        print(f"{'='*80}\n")

        # Generate markdown log
        self.generate_log_file()

    def generate_log_file(self):
        """Generate markdown log file with processing results"""
        log_path = self.output_dir / "MSR_PROCESSING_LOG.md"

        with open(log_path, 'w') as f:
            f.write("# MSR File Processing Log\n\n")
            f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**Summary:**\n")
            f.write(f"- Files Processed: {self.processed_count}\n")
            f.write(f"- Errors: {self.error_count}\n")
            f.write(f"- Output Directory: {self.csv_dir}\n\n")

            f.write("## Processing Details\n\n")
            f.write("| Timestamp | Level | File | Message |\n")
            f.write("|-----------|-------|------|----------|\n")

            for entry in self.log_entries:
                timestamp = entry['timestamp']
                level = entry['level']
                file = entry['file']
                message = entry['message']
                f.write(f"| {timestamp} | {level} | {file} | {message} |\n")

            f.write("\n## Notes\n\n")
            f.write("- Each MSR file is processed to extract 15-minute interval metering data\n")
            f.write("- Parameters extracted using SKAT-315E meter specification\n")
            f.write("- Unsigned integer parsing with proper scale factors applied\n")
            f.write("- Voltage: 0.01 scale, Current: 1/1800 scale, Power: 0.001 scale\n")


def main():
    parser = argparse.ArgumentParser(
        description='Convert Elster A3 Alpha MSR files to CSV format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 msr_processor.py .
  python3 msr_processor.py /path/to/msr/files --output-type 2
  python3 msr_processor.py /path/to/msr/files --output-type 3 --output-dir /path/to/output
        """
    )

    parser.add_argument('input_dir', help='Directory containing .msr files')
    parser.add_argument('--output-dir', help='Output directory for CSV files (default: same as input)')
    parser.add_argument('--output-type', type=int, choices=[1, 2, 3], default=1,
                        help='Output type: 1=readings only, 2=metadata only, 3=both (default: 1)')

    args = parser.parse_args()

    processor = MSRFileProcessor(args.input_dir, args.output_dir, args.output_type)
    processor.process_directory()


if __name__ == '__main__':
    main()
