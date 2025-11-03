#!/usr/bin/env python3
"""
Test script to validate adapters with real perfil1 and perfil2 CSV files.

Usage:
    python test_with_real_data.py <power_csv_path> <vi_csv_path>

Example:
    python test_with_real_data.py /path/to/perfil1-test.csv /path/to/perfil2-test.csv
"""

import asyncio
import sys
from pathlib import Path

from power_reading_csv_adapter import PowerReadingCSVAdapter
from vi_reading_csv_adapter import VIReadingCSVAdapter


async def test_power_readings(power_csv_path):
    """Test PowerReadingCSVAdapter with power CSV file"""
    print("\n" + "=" * 60)
    print(f"Testing PowerReadingCSVAdapter with {Path(power_csv_path).name}")
    print("=" * 60)

    adapter = PowerReadingCSVAdapter(power_csv_path)

    try:
        await adapter.connect()

        # Test single reads
        print("\n--- Single Reads (first 5) ---")
        for i in range(5):
            reading = await adapter.receive_reading()
            if reading is None:
                print(f"Row {i+1}: Stream exhausted (None)")
                break

            print(
                f"Row {i+1}: sr={reading.sr}, "
                f"ts={reading.timestamp}, "
                f"P_imp={reading.p_imported}, "
                f"Q_imp={reading.q_imported}, "
                f"P_exp={reading.p_exported}, "
                f"Q_exp={reading.q_exported}"
            )

        # Reset and test batch reads
        await adapter.disconnect()
        await adapter.connect()

        print("\n--- Batch Reads (first 3 batches of 10) ---")
        for batch_num in range(3):
            batch = await adapter.receive_batch(limit=10)
            if not batch:
                print(f"Batch {batch_num+1}: Stream exhausted (empty list)")
                break

            print(f"Batch {batch_num+1}: {len(batch)} readings")
            for reading in batch:
                print(
                    f"  sr={reading.sr:3d}, "
                    f"P_imp={reading.p_imported:6.2f}, "
                    f"Q_imp={reading.q_imported:6.2f}"
                )

    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        return False

    finally:
        await adapter.disconnect()

    return True


async def test_vi_readings(vi_csv_path):
    """Test VIReadingCSVAdapter with VI CSV file"""
    print("\n" + "=" * 60)
    print(f"Testing VIReadingCSVAdapter with {Path(vi_csv_path).name}")
    print("=" * 60)

    adapter = VIReadingCSVAdapter(vi_csv_path)

    try:
        await adapter.connect()

        # Test single reads
        print("\n--- Single Reads (first 5) ---")
        for i in range(5):
            reading = await adapter.receive_reading()
            if reading is None:
                print(f"Row {i+1}: Stream exhausted (None)")
                break

            print(
                f"Row {i+1}: sr={reading.sr}, "
                f"ts={reading.timestamp}, "
                f"V1={reading.v1:.1f}V, "
                f"I1={reading.i1:.2f}A, "
                f"FP={reading.fp:.2f}"
            )

        # Reset and test batch reads
        await adapter.disconnect()
        await adapter.connect()

        print("\n--- Batch Reads (first 3 batches of 10) ---")
        for batch_num in range(3):
            batch = await adapter.receive_batch(limit=10)
            if not batch:
                print(f"Batch {batch_num+1}: Stream exhausted (empty list)")
                break

            print(f"Batch {batch_num+1}: {len(batch)} readings")
            for reading in batch:
                print(
                    f"  sr={reading.sr:3d}, "
                    f"V1={reading.v1:6.1f}V, "
                    f"I1={reading.i1:6.2f}A, "
                    f"FP={reading.fp:.2f}"
                )

    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        return False

    finally:
        await adapter.disconnect()

    return True


async def test_stream_exhaustion(power_csv_path):
    """Test stream exhaustion behavior"""
    print("\n" + "=" * 60)
    print("Testing Stream Exhaustion Behavior")
    print("=" * 60)

    adapter = PowerReadingCSVAdapter(power_csv_path)

    try:
        await adapter.connect()

        # Read all readings
        count = 0
        while True:
            reading = await adapter.receive_reading()
            if reading is None:
                break
            count += 1

        print(f"Total readings in perfil1: {count}")

        # Try reading after exhaustion
        print("\nAfter exhaustion:")
        for i in range(3):
            reading = await adapter.receive_reading()
            print(f"  Call {i+1}: {reading}")

        assert reading is None, "Stream exhaustion failed"
        print("✓ Stream exhaustion working correctly")

    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        return False

    finally:
        await adapter.disconnect()

    return True


async def main(power_csv_path, vi_csv_path):
    """Run all tests"""
    print("\n" + "=" * 60)
    print("CSV Adapter Real Data Tests")
    print("=" * 60)

    # Check files exist
    if not Path(power_csv_path).exists():
        print(f"ERROR: {power_csv_path} not found")
        return 1

    if not Path(vi_csv_path).exists():
        print(f"ERROR: {vi_csv_path} not found")
        return 1

    results = []

    results.append(("Power Readings", await test_power_readings(power_csv_path)))
    results.append(("VI Readings", await test_vi_readings(vi_csv_path)))
    results.append(("Stream Exhaustion", await test_stream_exhaustion(power_csv_path)))

    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    passed = 0
    failed = 0

    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
        if result:
            passed += 1
        else:
            failed += 1

    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python test_with_real_data.py <power_csv_path> <vi_csv_path>")
        print()
        print("Example:")
        print("  python test_with_real_data.py perfil1-test.csv perfil2-test.csv")
        sys.exit(1)

    power_csv = sys.argv[1]
    vi_csv = sys.argv[2]

    exit_code = asyncio.run(main(power_csv, vi_csv))
    sys.exit(exit_code)
