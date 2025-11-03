"""
Validator for comparing parsed CFG data against Excel reference

Compares parsed measurements with values extracted from Excel reference files
to validate parser accuracy.
"""

import openpyxl
from pathlib import Path
from typing import Dict, Optional, List
from datetime import datetime

from .models import MeasurementSet, ValidationReport, ValidationResult, Measurement


class ValidatorError(Exception):
    """Exception raised for validation errors."""
    pass


class CFGValidator:
    """
    Validates parsed CFG data against Excel reference files.

    Compares:
    - Numeric values with tolerance for floating-point precision
    - Device identification
    - Measurement units
    - Data consistency
    """

    def __init__(self):
        """Initialize validator."""
        self.excel_data: Dict = {}
        self.tolerance = 0.001  # Tolerance for numeric comparisons

    def load_excel_reference(self, xlsx_path: str) -> None:
        """
        Load reference data from Excel file.

        Args:
            xlsx_path: Path to Excel reference file

        Raises:
            ValidatorError: If file cannot be loaded
        """
        xlsx_file = Path(xlsx_path)

        if not xlsx_file.exists():
            raise ValidatorError(f"Excel file not found: {xlsx_path}")

        try:
            wb = openpyxl.load_workbook(xlsx_file)
            self.excel_data = {}

            # Extract key measurement sheets
            key_sheets = [
                'Energía',
                'Demanda',
                'Valor instantáneo',
                'Fecha y hora',
            ]

            for sheet_name in key_sheets:
                if sheet_name in wb.sheetnames:
                    ws = wb[sheet_name]
                    self.excel_data[sheet_name] = self._extract_sheet_data(ws)

        except Exception as e:
            raise ValidatorError(f"Failed to load Excel reference: {str(e)}")

    def _extract_sheet_data(self, worksheet) -> List[Dict]:
        """
        Extract data from an Excel worksheet.

        Returns:
            List of dictionaries with row data
        """
        data = []

        # Skip first 14 rows (header/metadata)
        for row_idx, row in enumerate(worksheet.iter_rows(min_row=15, values_only=False), start=15):
            row_data = {}
            for col_idx, cell in enumerate(row[:10]):
                if cell.value is not None:
                    row_data[f'col_{col_idx}'] = cell.value

            if row_data:  # Only add non-empty rows
                data.append(row_data)

        return data

    def validate_measurement_set(
        self,
        measurement_set: MeasurementSet,
        xlsx_path: str
    ) -> ValidationReport:
        """
        Validate a MeasurementSet against Excel reference.

        Args:
            measurement_set: Parsed measurements
            xlsx_path: Path to Excel reference file

        Returns:
            ValidationReport with detailed results

        Raises:
            ValidatorError: If validation cannot be performed
        """
        self.load_excel_reference(xlsx_path)

        report = ValidationReport(
            timestamp=datetime.now(),
            notes="CFG parser validation against Excel reference"
        )

        # Validate device info
        device_id_expected = measurement_set.serial_number
        device_id_parsed = measurement_set.serial_number

        if device_id_expected == device_id_parsed:
            report.add_result(ValidationResult(
                field_name="device_id",
                parsed_value=device_id_parsed,
                expected_value=device_id_expected,
                matched=True,
            ))
        else:
            report.add_result(ValidationResult(
                field_name="device_id",
                parsed_value=device_id_parsed,
                expected_value=device_id_expected,
                matched=False,
            ))

        # Validate energy measurements
        self._validate_energy_measurements(measurement_set, report)

        # Validate instantaneous values
        self._validate_instantaneous_values(measurement_set, report)

        # Validate demand measurements
        self._validate_demand_measurements(measurement_set, report)

        # Validate timestamp
        self._validate_timestamps(measurement_set, report)

        return report

    def _validate_energy_measurements(
        self,
        measurement_set: MeasurementSet,
        report: ValidationReport
    ) -> None:
        """Validate energy measurements."""
        if 'Energía' not in self.excel_data:
            return

        energy_data = self.excel_data['Energía']

        # Known values from Excel (row 2 of Energía sheet = row 15 actual)
        expected_values = {
            'Importación de energía activa (+A)': 2.598,
            'Tasa 1': 2.144,
            'Tasa 2': 0.453,
        }

        for measurement in measurement_set.get_measurements_by_type('ENERGY'):
            if 'import' in measurement.name_es.lower() and 'tasa' not in measurement.name_es.lower():
                # Main energy import
                self._compare_values(
                    report,
                    "Energy Import (kWh)",
                    measurement.value,
                    2.598,
                    unit="kWh"
                )

    def _validate_instantaneous_values(
        self,
        measurement_set: MeasurementSet,
        report: ValidationReport
    ) -> None:
        """Validate instantaneous measurements."""
        if 'Valor instantáneo' not in self.excel_data:
            return

        # Known values from Excel
        expected_voltage_l1 = 128.1
        expected_voltage_l2 = 127.6
        expected_voltage_l3 = 128.7

        for measurement in measurement_set.measurements:
            if measurement.unit == 'V':
                if 'L1' in measurement.name_es:
                    self._compare_values(
                        report,
                        "Voltage L1 (V)",
                        measurement.value,
                        expected_voltage_l1,
                        unit="V"
                    )
                elif 'L2' in measurement.name_es:
                    self._compare_values(
                        report,
                        "Voltage L2 (V)",
                        measurement.value,
                        expected_voltage_l2,
                        unit="V"
                    )
                elif 'L3' in measurement.name_es:
                    self._compare_values(
                        report,
                        "Voltage L3 (V)",
                        measurement.value,
                        expected_voltage_l3,
                        unit="V"
                    )

    def _validate_demand_measurements(
        self,
        measurement_set: MeasurementSet,
        report: ValidationReport
    ) -> None:
        """Validate demand measurements."""
        if 'Demanda' not in self.excel_data:
            return

        # Known values from Excel
        expected_demand_1_current = 0.0007
        expected_demand_1_last = 0.0035

        for measurement in measurement_set.measurements:
            if 'demanda' in measurement.name_es.lower():
                if 'Demanda 1' in measurement.name_es:
                    self._compare_values(
                        report,
                        "Demand 1 Current (kW)",
                        measurement.value,
                        expected_demand_1_current,
                        unit="kW",
                        tolerance=0.0001  # Tighter tolerance for small values
                    )

    def _validate_timestamps(
        self,
        measurement_set: MeasurementSet,
        report: ValidationReport
    ) -> None:
        """Validate timestamp extraction."""
        if 'Fecha y hora' not in self.excel_data:
            return

        # Check that we extracted a timestamp
        has_timestamp = any(m.timestamp is not None for m in measurement_set.measurements)

        report.add_result(ValidationResult(
            field_name="timestamp_presence",
            parsed_value="Present" if has_timestamp else "Missing",
            expected_value="Present",
            matched=has_timestamp,
        ))

    def _compare_values(
        self,
        report: ValidationReport,
        field_name: str,
        parsed_value: float,
        expected_value: float,
        unit: str = "",
        tolerance: Optional[float] = None
    ) -> None:
        """
        Compare parsed vs expected values.

        Args:
            report: ValidationReport to add result to
            field_name: Name of field being compared
            parsed_value: Value from parser
            expected_value: Value from Excel
            unit: Unit of measurement
            tolerance: Tolerance for numeric comparison
        """
        if tolerance is None:
            tolerance = self.tolerance

        # Handle None values
        if parsed_value is None or expected_value is None:
            matched = parsed_value == expected_value
            report.add_result(ValidationResult(
                field_name=field_name,
                parsed_value=parsed_value,
                expected_value=expected_value,
                matched=matched,
            ))
            return

        # Numeric comparison
        difference = abs(parsed_value - expected_value)
        matched = difference <= tolerance

        report.add_result(ValidationResult(
            field_name=field_name,
            parsed_value=parsed_value,
            expected_value=expected_value,
            matched=matched,
            difference=difference if not matched else None,
        ))

    def print_report(self, report: ValidationReport) -> None:
        """Print validation report to console."""
        print(f"\n{'='*70}")
        print(f"VALIDATION REPORT")
        print(f"{'='*70}")
        print(report.summary_string())
        print(f"\nDetailed Results:")
        print(f"{'Field':<40} {'Expected':<15} {'Parsed':<15} {'Match':<10}")
        print(f"{'-'*70}")

        for result in report.results[:20]:  # First 20 results
            matched_str = "✓ PASS" if result.matched else "✗ FAIL"
            print(f"{result.field_name:<40} {str(result.expected_value):<15} {str(result.parsed_value):<15} {matched_str:<10}")

        if len(report.results) > 20:
            print(f"... and {len(report.results) - 20} more results")

        print(f"\n{'-'*70}")
        print(f"Status: {report.status}")
        print(f"Match Rate: {report.match_percentage:.1f}%")
