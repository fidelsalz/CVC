#!/usr/bin/env python3
"""
CFG Parser Integration Test and Validation Script

Parses the current CFG file and validates against Excel reference.
Generates detailed reports and exports data to CSV.

Usage:
    python parse_and_validate.py [--cfg-file CFG_FILE] [--xlsx-file XLSX_FILE] [--output-dir OUTPUT_DIR]
"""

import sys
import json
import csv
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.cfg_parser import CFGParser, CFGParseError
from src.validator import CFGValidator, ValidatorError
from src.models import MeasurementSet, Measurement


class ParseAndValidate:
    """Main test and validation script."""

    def __init__(
        self,
        cfg_file: Optional[str] = None,
        xlsx_file: Optional[str] = None,
        output_dir: Optional[str] = None
    ):
        """
        Initialize parser and validator.

        Args:
            cfg_file: Path to CFG file (default: auto-detect from /test/)
            xlsx_file: Path to XLSX reference file (default: auto-detect from /test/)
            output_dir: Output directory for results (default: /output/)
        """
        self.project_root = Path(__file__).parent.parent

        # Auto-detect files if not provided
        if not cfg_file:
            cfg_candidates = list((self.project_root / 'test').glob('*.cfg'))
            if cfg_candidates:
                cfg_file = str(cfg_candidates[0])

        if not xlsx_file:
            xlsx_candidates = list((self.project_root / 'test').glob('*.xlsx'))
            if xlsx_candidates:
                xlsx_file = str(xlsx_candidates[0])

        if not output_dir:
            output_dir = str(self.project_root / 'output')

        self.cfg_file = cfg_file
        self.xlsx_file = xlsx_file
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.parser = CFGParser()
        self.validator = CFGValidator()
        self.measurement_set: Optional[MeasurementSet] = None

    def run(self) -> int:
        """
        Run complete parse and validation process.

        Returns:
            0 if successful, 1 if errors occurred
        """
        print(f"\n{'='*70}")
        print(f"CFG Parser Integration Test & Validation")
        print(f"{'='*70}\n")

        # Print configuration
        print(f"Configuration:")
        print(f"  CFG File: {self.cfg_file}")
        print(f"  XLSX File: {self.xlsx_file}")
        print(f"  Output Dir: {self.output_dir}")
        print()

        # Step 1: Parse CFG file
        print(f"Step 1: Parsing CFG file...")
        try:
            self.measurement_set = self.parser.parse_file(self.cfg_file)
            print(f"  ✓ Parsed successfully")
            print(f"    - Device ID: {self.measurement_set.device_id}")
            print(f"    - Serial Number: {self.measurement_set.serial_number}")
            print(f"    - Total Items: {self.measurement_set.total_items}")
            print(f"    - Measurements Extracted: {len(self.measurement_set.measurements)}")
            print(f"    - Templates: {len(self.measurement_set.templates)}")
            print()
        except CFGParseError as e:
            print(f"  ✗ Parse failed: {str(e)}")
            return 1

        # Step 2: Validate measurements
        if self.xlsx_file:
            print(f"Step 2: Validating against Excel reference...")
            try:
                report = self.validator.validate_measurement_set(
                    self.measurement_set,
                    self.xlsx_file
                )
                self.validator.print_report(report)

                # Save validation report
                self._save_validation_report(report)
                print(f"  ✓ Validation report saved")
                print()
            except ValidatorError as e:
                print(f"  ✗ Validation failed: {str(e)}")
                print()
        else:
            print(f"Step 2: Skipping validation (no Excel file)")
            print()

        # Step 3: Export to CSV
        print(f"Step 3: Exporting measurements to CSV...")
        csv_file = self._export_to_csv()
        print(f"  ✓ Exported to {csv_file}")
        print()

        # Step 4: Print summary
        self._print_summary()

        return 0

    def _save_validation_report(self, report) -> None:
        """Save detailed validation report to JSON."""
        report_file = self.output_dir / 'validation_report.json'

        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report.to_json())

    def _export_to_csv(self) -> str:
        """
        Export measurements to CSV format.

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
                'Timestamp',
                'Phase',
                'Raw_Value',
                'Scaled_Value',
                'Unit',
                'Name_Spanish',
                'DLMS_ID',
            ])

            # Data rows
            for measurement in self.measurement_set.measurements:
                writer.writerow([
                    measurement.device_id,
                    self.measurement_set.serial_number,
                    measurement.template_id,
                    measurement.measurement_type.value if measurement.measurement_type else '',
                    measurement.timestamp.isoformat() if measurement.timestamp else '',
                    measurement.phase.value if measurement.phase else '',
                    measurement.raw_value,
                    f"{measurement.value:.6f}" if isinstance(measurement.value, float) else measurement.value,
                    measurement.unit,
                    measurement.name_es,
                    measurement.dlms_id,
                ])

        return str(csv_file)

    def _print_summary(self) -> None:
        """Print summary statistics."""
        print(f"{'='*70}")
        print(f"SUMMARY")
        print(f"{'='*70}\n")

        print(f"Measurements Extracted: {len(self.measurement_set.measurements)}")
        print(f"Parse Errors: {self.measurement_set.error_count}")
        print(f"Validation Status: {self.measurement_set.validation_status}\n")

        # By type
        type_summary = self.measurement_set.measurement_summary()
        print(f"Measurements by Type:")
        for mtype, count in sorted(type_summary.items()):
            print(f"  - {mtype}: {count}")

        # By phase
        phase_summary = self.measurement_set.phase_summary()
        print(f"\nMeasurements by Phase:")
        for phase, count in sorted(phase_summary.items()):
            print(f"  - {phase}: {count}")

        # Device info
        if self.measurement_set.device_info:
            print(f"\nDevice Information:")
            print(f"  Serial: {self.measurement_set.device_info.serial_number}")
            print(f"  Model: {self.measurement_set.device_info.model}")
            print(f"  Hardware: {self.measurement_set.device_info.hardware_version}")

        print(f"\nOutput Files:")
        print(f"  - {self.output_dir / f'parsed_data_{self.measurement_set.serial_number}.csv'}")
        print(f"  - {self.output_dir / 'validation_report.json'}")

        print(f"\n{'='*70}\n")


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Parse CFG meter file and validate against Excel reference"
    )
    parser.add_argument(
        '--cfg-file',
        help='Path to CFG file',
        default=None
    )
    parser.add_argument(
        '--xlsx-file',
        help='Path to Excel reference file',
        default=None
    )
    parser.add_argument(
        '--output-dir',
        help='Output directory for results',
        default=None
    )

    args = parser.parse_args()

    # Run parse and validate
    pv = ParseAndValidate(
        cfg_file=args.cfg_file,
        xlsx_file=args.xlsx_file,
        output_dir=args.output_dir
    )

    return pv.run()


if __name__ == '__main__':
    sys.exit(main())
