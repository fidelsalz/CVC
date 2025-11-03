"""
Hexagon Architecture - Main Entry Point
Demonstrates the complete flow: Adapter → Port → Use Case
"""

from adapters import ArrayMeterReadingAdapter, METER_READINGS_DATA
from application import MeterReadingUseCase


def main():
    """Main execution demonstrating hexagonal architecture"""

    print("=" * 80)
    print("HEXAGONAL ARCHITECTURE - METER READING SYSTEM")
    print("=" * 80)
    print()

    # Step 1: Create the adapter (bridges external data to the port)
    print("1. Creating adapter with meter readings data...")
    adapter = ArrayMeterReadingAdapter(METER_READINGS_DATA)
    print(f"   ✓ Adapter initialized with {len(METER_READINGS_DATA)} readings")
    print()

    # Step 2: Create the use case (core application logic)
    print("2. Creating use case with dependency injection...")
    use_case = MeterReadingUseCase(adapter)
    print("   ✓ Use case created with adapter as dependency")
    print()

    # Step 3: Get readings from adapter and process through use case
    print("3. Processing meter readings...")
    print("-" * 80)
    readings = adapter.get_all_readings()
    use_case.consume_readings(readings)
    print("-" * 80)
    print()

    # Step 4: Summary
    print("4. Processing Summary:")
    print(f"   ✓ Total readings processed: {len(readings)}")
    print(f"   ✓ Architecture: Adapter → Port → Use Case")
    print()
    print("=" * 80)


if __name__ == "__main__":
    main()
