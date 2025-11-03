#!/usr/bin/env python3
"""
CFG Parser - Pure Parsing Script (No Validation)

Parses .cfg files and exports results to CSV and JSON.
Does NOT validate against Excel references.

Usage:
    python parse_cfg.py <cfg_file> [--output-dir OUTPUT_DIR]
    python parse_cfg.py test/test1.cfg
    python parse_cfg.py test/test2.cfg --output-dir output/
"""

import sys
import csv
import json
from pathlib import Path
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.cfg_parser import CFGParser, CFGParseError
from src.models import MeasurementSet


class CFGParseScript:
    """Pure CFG parsing script."""

    def __init__(self, cfg_file: str, output_dir: str = None):
        """
        Initialize parser.

        Args:
            cfg_file: Path to CFG file
            output_dir: Output directory (default: ./output)
        """
        self.cfg_file = Path(cfg_file)
        self.output_dir = Path(output_dir or "output")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.parser = CFGParser()
        self.measurement_set: MeasurementSet = None

    def run(self) -> int:
        """
        Run CFG parsing.

        Returns:
            0 if successful, 1 if error
        """
        print(f"\n{'='*70}")
        print(f"CFG Parser - Pure Parsing Script")
        print(f"{'='*70}\n")

        print(f"Input:")
        print(f"  CFG File: {self.cfg_file}")
        print(f"  Output Dir: {self.output_dir}")
        print()

        # Validate input file exists
        if not self.cfg_file.exists():
            print(f"✗ ERROR: CFG file not found: {self.cfg_file}")
            return 1

        # Parse CFG
        print(f"Step 1: Parsing CFG file...")
        try:
            self.measurement_set = self.parser.parse_file(str(self.cfg_file))
            print(f"  ✓ Parsed successfully")
            print(f"    - Device ID: {self.measurement_set.device_id}")
            print(f"    - Serial Number: {self.measurement_set.serial_number}")
            print(f"    - Total Items in CFG: {self.measurement_set.total_items}")
            print(f"    - Measurements Extracted: {len(self.measurement_set.measurements)}")
            print(f"    - Templates: {len(self.measurement_set.templates)}")
            print(f"    - Errors: {self.measurement_set.error_count}")
            print()
        except CFGParseError as e:
            print(f"  ✗ Parse failed: {str(e)}")
            return 1

        # Export to CSV
        print(f"Step 2: Exporting to CSV...")
        csv_file = self._export_to_csv()
        print(f"  ✓ Exported: {csv_file}")
        print()

        # Export to JSON
        print(f"Step 3: Exporting to JSON...")
        json_file = self._export_to_json()
        print(f"  ✓ Exported: {json_file}")
        print()

        # Print summary
        self._print_summary()

        return 0

    def _export_to_csv(self) -> str:
        """
        Export measurements to CSV.

        Returns:
            Path to CSV file
        """
        csv_file = self.output_dir / f'parsed_data_{self.measurement_set.serial_number}.csv'

        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            # Header row
            writer.writerow([
                'Device_ID',
                'Serial_Number',
                'Template_ID',
                'Measurement_Type',
                'Phase',
                'Raw_Value',
                'Scaled_Value',
                'Unit',
                'Name_Spanish',
                'DLMS_ID',
                'Timestamp',
            ])

            # Data rows
            for measurement in self.measurement_set.measurements:
                writer.writerow([
                    measurement.device_id,
                    self.measurement_set.serial_number,
                    measurement.template_id,
                    measurement.measurement_type.value if measurement.measurement_type else '',
                    measurement.phase.value if measurement.phase else '',
                    measurement.raw_value,
                    f"{measurement.value:.6f}" if isinstance(measurement.value, float) else measurement.value,
                    measurement.unit,
                    measurement.name_es,
                    measurement.dlms_id,
                    measurement.timestamp.isoformat() if measurement.timestamp else '',
                ])

        return str(csv_file)

    def _export_to_json(self) -> str:
        """
        Export measurements to JSON.

        Returns:
            Path to JSON file
        """
        json_file = self.output_dir / f'parsed_data_{self.measurement_set.serial_number}.json'

        with open(json_file, 'w', encoding='utf-8') as f:
            f.write(self.measurement_set.to_json(indent=2))

        return str(json_file)

    def _print_summary(self) -> None:
        """Print summary statistics."""
        print(f"{'='*70}")
        print(f"SUMMARY")
        print(f"{'='*70}\n")

        print(f"Measurements Extracted: {len(self.measurement_set.measurements)}")
        print(f"Parse Errors: {self.measurement_set.error_count}")
        print(f"File Source: {self.measurement_set.file_source}")
        print(f"Extraction Time: {self.measurement_set.extraction_timestamp}")
        print()

        # By type
        type_summary = self.measurement_set.measurement_summary()
        print(f"Measurements by Type:")
        for mtype, count in sorted(type_summary.items()):
            print(f"  - {mtype}: {count}")
        print()

        # By phase
        phase_summary = self.measurement_set.phase_summary()
        print(f"Measurements by Phase:")
        for phase, count in sorted(phase_summary.items()):
            print(f"  - {phase}: {count}")
        print()

        print(f"Output Files:")
        print(f"  - CSV: {self.output_dir}/parsed_data_{self.measurement_set.serial_number}.csv")
        print(f"  - JSON: {self.output_dir}/parsed_data_{self.measurement_set.serial_number}.json")
        print()


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Parse CFG files and export to CSV/JSON (no validation)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python parse_cfg.py test/test1.cfg
  python parse_cfg.py test/test2.cfg --output-dir output/results
  python parse_cfg.py meter_data.cfg --output-dir /tmp/meters
        """
    )

    parser.add_argument(
        'cfg_file',
        help='Path to CFG file to parse'
    )

    parser.add_argument(
        '--output-dir',
        default='output',
        help='Output directory for CSV/JSON files (default: output/)'
    )

    args = parser.parse_args()

    script = CFGParseScript(args.cfg_file, args.output_dir)
    return script.run()


if __name__ == '__main__':
    sys.exit(main())
