#!/usr/bin/env python3
"""
MSR File Processor - Converts Elster A3 Alpha MSR files to CSV format

Processes DLMS/COSEM encoded .msr files and extracts 15-minute interval
metering data into tab-separated CSV files with timestamp and power values.

Usage:
    python3 msr_processor.py <input_directory> [--output-dir OUTPUT_DIRECTORY]
    
Example:
    python3 msr_processor.py /path/to/msr/files
    python3 msr_processor.py /path/to/msr/files --output-dir /path/to/output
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
    
    def __init__(self, input_dir, output_dir=None):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir) if output_dir else self.input_dir
        self.csv_dir = self.output_dir / "csv"
        self.csv_dir.mkdir(parents=True, exist_ok=True)
        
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

            # First pass: look for long digit sequences that contain timestamp
            # Pattern: Reading ID (8 digits) + Timestamp (12 digits) = 20 digits
            for line in lines:
                digit_sequences = re.findall(r'\d+', line)
                for seq in digit_sequences:
                    # Check for 20-digit sequence (8-digit reading ID + 12-digit timestamp)
                    if len(seq) == 20 and reading_id is None:
                        # Extract reading ID (first 8) and timestamp (next 12)
                        potential_reading_id = seq[0:8]
                        potential_timestamp = seq[8:20]

                        # Validate timestamp as ddmmyyhhhmmss
                        try:
                            day = int(potential_timestamp[0:2])
                            month = int(potential_timestamp[2:4])
                            year = int(potential_timestamp[4:6])
                            hour = int(potential_timestamp[6:8])
                            minute = int(potential_timestamp[8:10])
                            second = int(potential_timestamp[10:12])

                            # Check if values are reasonable
                            if (1 <= day <= 31 and 1 <= month <= 12 and
                                0 <= hour <= 23 and 0 <= minute <= 59 and 0 <= second <= 59):
                                reading_id = potential_reading_id
                                timestamp = potential_timestamp
                                break
                        except:
                            pass

                    # Also check for standalone 12-digit timestamp
                    elif len(seq) == 12 and timestamp is None:
                        try:
                            day = int(seq[0:2])
                            month = int(seq[2:4])
                            year = int(seq[4:6])
                            hour = int(seq[6:8])
                            minute = int(seq[8:10])
                            second = int(seq[10:12])

                            if (1 <= day <= 31 and 1 <= month <= 12 and
                                0 <= hour <= 23 and 0 <= minute <= 59 and 0 <= second <= 59):
                                timestamp = seq
                        except:
                            pass

                    # Check for 8-digit reading ID (if not found in 20-digit sequence)
                    elif len(seq) == 8 and reading_id is None and timestamp is None:
                        reading_id = seq

            # Second pass: look for PV- or DV- codes for meter ID
            for line in lines:
                if 'PV-' in line or 'DV-' in line:
                    parts = line.split()
                    for part in parts:
                        if 'PV-' in part or 'DV-' in part:
                            meter_id = part.replace('A3R', '').strip()
                            break

            return meter_id, reading_id, timestamp
        except Exception as e:
            return "Unknown", None, None

    def parse_timestamp(self, timestamp_str):
        """Parse timestamp from ddmmyyhhhmmss format to datetime object

        Returns datetime object representing the start of the reading period
        """
        if not timestamp_str or len(timestamp_str) < 12:
            return None

        try:
            day = int(timestamp_str[0:2])
            month = int(timestamp_str[2:4])
            year = int(timestamp_str[4:6])
            hour = int(timestamp_str[6:8])
            minute = int(timestamp_str[8:10])

            # Assume year is 20xx (2024, 2025, etc)
            full_year = 2000 + year

            dt = datetime(full_year, month, day, hour, minute, 0)
            return dt
        except:
            return None
    
    def extract_profile_data(self, data):
        """Extract 15-minute interval readings from profile data section"""
        records = []
        
        try:
            # Profile data typically starts around 0x7000
            # Search for records with valid float values
            data_start = 0x7000
            data_end = len(data) - 500
            
            offset = data_start
            while offset < data_end:
                try:
                    # Try to read 4 float values
                    section = data[offset:offset+32]
                    if len(section) < 16:
                        break
                    
                    # Decode as 4 little-endian floats
                    f1 = struct.unpack('<f', section[0:4])[0]
                    f2 = struct.unpack('<f', section[4:8])[0]
                    f3 = struct.unpack('<f', section[8:12])[0]
                    f4 = struct.unpack('<f', section[12:16])[0]
                    
                    # Check if values are reasonable (0-10 kW range for power)
                    if (0 <= f1 <= 10 and 0 <= f2 <= 10 and 
                        0 <= f3 <= 10 and 0 <= f4 <= 10):
                        
                        # Store record
                        records.append({
                            'offset': offset,
                            'active_p1': f1,
                            'active_p2': f2,
                            'reactive_p1': f3,
                            'reactive_p2': f4,
                            'metadata': section[16:24].hex() if len(section) >= 24 else ""
                        })
                        
                        offset += 20  # Move to next likely record
                    else:
                        offset += 1
                except:
                    offset += 1
            
            return records
        except Exception as e:
            return []
    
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

            # Generate CSV output
            csv_filename = msr_file.stem + ".csv"
            csv_path = self.csv_dir / csv_filename

            # Generate timestamps for each 15-minute interval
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
                            record['active_p1'],
                            record['active_p2'],
                            record['reactive_p1'],
                            record['reactive_p2']
                        ])

                        # Add 15 minutes for next record
                        # datetime handles day/month/year rollover automatically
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
                            record['active_p1'],
                            record['active_p2'],
                            record['reactive_p1'],
                            record['reactive_p2']
                        ])
                        row_count += 1

            self.log("SUCCESS", filename, f"Generated CSV with {row_count} records -> {csv_filename}")
            self.processed_count += 1
            return row_count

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
                filename = entry['file']
                message = entry['message']
                f.write(f"| {timestamp} | {level} | {filename} | {message} |\n")
            
            f.write("\n## Notes\n\n")
            f.write("- Each MSR file is processed to extract 15-minute interval metering data\n")
            f.write("- CSV files contain: Meter ID, Date, Time, Active Power (L1/L2), Reactive Power (L1/L2)\n")
            f.write("- Timestamps are reconstructed from record positions (15-minute intervals)\n")
            f.write("- For detailed format information, see `msr_complete_analysis.md`\n")
        
        print(f"Log file generated: {log_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Convert Elster A3 Alpha MSR files to CSV format',
        epilog='Example: python3 msr_processor.py /path/to/msr/files --output-dir /path/to/output'
    )
    parser.add_argument(
        'input_dir',
        help='Input directory containing .msr files'
    )
    parser.add_argument(
        '--output-dir',
        help='Output directory (default: same as input directory)',
        default=None
    )
    
    args = parser.parse_args()
    
    # Validate input directory
    input_path = Path(args.input_dir)
    if not input_path.exists():
        print(f"Error: Input directory not found: {args.input_dir}")
        sys.exit(1)
    
    if not input_path.is_dir():
        print(f"Error: Input path is not a directory: {args.input_dir}")
        sys.exit(1)
    
    # Process files
    processor = MSRFileProcessor(input_path, args.output_dir)
    processor.process_directory()


if __name__ == "__main__":
    main()
