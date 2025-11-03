#!/usr/bin/env python3
"""
Validator - Pure Validation Script (No Parsing)

Validates parsed CFG results (JSON) against Excel reference files.
Does NOT parse CFG files - that's done separately.

Usage:
    python validate_results.py <parsed_json> <reference_xlsx> [--output-dir OUTPUT_DIR]
    python validate_results.py output/parsed_data_27872306.json test/test1.xlsx
    python validate_results.py output/parsed_data.json reference.xlsx --output-dir output/validation
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.validator import CFGValidator, ValidatorError
from src.models import MeasurementSet


class ValidateScript:
    """Pure validation script."""

    def __init__(self, parsed_json: str, reference_xlsx: str, output_dir: str = None):
        """
        Initialize validator.

        Args:
            parsed_json: Path to parsed JSON file from parse_cfg.py
            reference_xlsx: Path to reference Excel file
            output_dir: Output directory (default: ./output)
        """
        self.parsed_json = Path(parsed_json)
        self.reference_xlsx = Path(reference_xlsx)
        self.output_dir = Path(output_dir or "output")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.validator = CFGValidator()
        self.measurement_set: MeasurementSet = None
        self.report = None

    def run(self) -> int:
        """
        Run validation.

        Returns:
            0 if successful, 1 if error
        """
        print(f"\n{'='*70}")
        print(f"Validator - Pure Validation Script")
        print(f"{'='*70}\n")

        print(f"Input:")
        print(f"  Parsed JSON: {self.parsed_json}")
        print(f"  Reference XLSX: {self.reference_xlsx}")
        print(f"  Output Dir: {self.output_dir}")
        print()

        # Validate input files exist
        if not self.parsed_json.exists():
            print(f"✗ ERROR: Parsed JSON not found: {self.parsed_json}")
            return 1

        if not self.reference_xlsx.exists():
            print(f"✗ ERROR: Reference XLSX not found: {self.reference_xlsx}")
            return 1

        # Load parsed data
        print(f"Step 1: Loading parsed data from JSON...")
        try:
            with open(self.parsed_json, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.measurement_set = MeasurementSet(
                device_id=data['device_id'],
                serial_number=data['serial_number'],
                device_info=None,  # Simplified
                measurements=[],
                templates=[],
                file_source=data.get('file_source'),
                total_items=data.get('total_items', 0),
                error_count=data.get('error_count', 0),
            )
            print(f"  ✓ Loaded successfully")
            print(f"    - Device ID: {self.measurement_set.device_id}")
            print(f"    - Serial Number: {self.measurement_set.serial_number}")
            print()
        except Exception as e:
            print(f"  ✗ Failed to load JSON: {str(e)}")
            return 1

        # Validate against Excel
        print(f"Step 2: Validating against Excel reference...")
        try:
            self.report = self.validator.validate_measurement_set(
                self.measurement_set,
                str(self.reference_xlsx)
            )
            self.validator.print_report(self.report)
            print()
        except ValidatorError as e:
            print(f"  ✗ Validation error: {str(e)}")
            return 1

        # Save validation report
        print(f"Step 3: Saving validation report...")
        report_file = self._save_report()
        print(f"  ✓ Saved: {report_file}")
        print()

        # Print summary
        self._print_summary()

        return 0

    def _save_report(self) -> str:
        """
        Save validation report to JSON.

        Returns:
            Path to report file
        """
        report_file = self.output_dir / f'validation_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'

        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(self.report.to_json(indent=2))

        return str(report_file)

    def _print_summary(self) -> None:
        """Print summary statistics."""
        print(f"{'='*70}")
        print(f"VALIDATION SUMMARY")
        print(f"{'='*70}\n")

        print(f"Total Comparisons: {self.report.total_comparisons}")
        print(f"Matched: {self.report.matched}")
        print(f"Failed: {self.report.failed}")
        print(f"Match Percentage: {self.report.match_percentage:.2f}%")
        print(f"Status: {self.report.status}")
        print()

        if self.report.failed > 0:
            print(f"Failed Comparisons (first 5):")
            for result in self.report.results[:5]:
                if not result.matched:
                    print(f"  - {result.field_name}")
                    print(f"    Parsed: {result.parsed_value}")
                    print(f"    Expected: {result.expected_value}")
                    if result.difference:
                        print(f"    Difference: {result.difference}")
            print()

        print(f"Output:")
        print(f"  - Report: {self.output_dir}/validation_report_*.json")
        print()


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Validate parsed CFG results against Excel reference",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python validate_results.py output/parsed_data_27872306.json test/test1.xlsx
  python validate_results.py output/parsed_data.json reference.xlsx --output-dir output/validation
  python validate_results.py /tmp/meter1.json /tmp/meter1_ref.xlsx
        """
    )

    parser.add_argument(
        'parsed_json',
        help='Path to parsed JSON file (from parse_cfg.py)'
    )

    parser.add_argument(
        'reference_xlsx',
        help='Path to reference Excel file'
    )

    parser.add_argument(
        '--output-dir',
        default='output',
        help='Output directory for validation report (default: output/)'
    )

    args = parser.parse_args()

    script = ValidateScript(args.parsed_json, args.reference_xlsx, args.output_dir)
    return script.run()


if __name__ == '__main__':
    sys.exit(main())
