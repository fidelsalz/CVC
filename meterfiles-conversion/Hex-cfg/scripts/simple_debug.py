#!/usr/bin/env python3
"""
Simple Debug - Look for actual patterns in profile buffers
"""

import sys
import json
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).parent.parent))

def debug_buffer(cfg_file: str) -> None:
    """Debug first profile buffer."""
    cfg_path = Path(cfg_file)

    with open(cfg_path, 'r') as f:
        cfg_data = json.load(f)

    # Find first large profile buffer
    for template_idx, template in enumerate(cfg_data):
        if 'ProfileGeneric=' not in template.get('TemplateName', ''):
            continue

        items = template.get('DataItems', [])
        for item in items:
            buffer_hex = item.get('Value', '')
            if not buffer_hex or len(buffer_hex) < 1000:
                continue

            print(f"\nTemplate: {template.get('TemplateName')}")
            print(f"Buffer size: {len(buffer_hex)} hex chars ({len(buffer_hex)//2} bytes)\n")

            try:
                hex_bytes = bytes.fromhex(buffer_hex)

                # Look for year patterns (07E9 = 2025, 07EA = 2026, etc.)
                print("Searching for timestamps (year markers)...")
                for year_bytes in [b'\x07\xe9', b'\x07\xea', b'\x07\xeb']:
                    count = hex_bytes.count(year_bytes)
                    year = 2024 + int.from_bytes(year_bytes, 'big') - 0x07E8
                    if count > 0:
                        print(f"  Found {hex(int.from_bytes(year_bytes, 'big'))}: {count} times (year {year})")

                # Look for 09 0C pattern (common timestamp marker)
                pattern = bytes([0x09, 0x0c])
                count = hex_bytes.count(pattern)
                print(f"\n  Pattern 09 0C: {count} times")

                # Find first occurrence of 09 0C
                if count > 0:
                    pos = hex_bytes.find(pattern)
                    context = hex_bytes[max(0, pos-10):min(len(hex_bytes), pos+50)]
                    print(f"    First occurrence at byte {pos}")
                    print(f"    Context: {context.hex()}")

                # Look for common value patterns
                print(f"\nMost common bytes (top 15):")
                byte_counts = Counter(hex_bytes)
                for byte_val, count in byte_counts.most_common(15):
                    pct = (count / len(hex_bytes)) * 100
                    print(f"  {hex(byte_val):>4s}: {count:6d} ({pct:5.1f}%)")

                # Look for record delimiters
                print(f"\nLooking for potential record markers...")
                patterns = {
                    'FF': 0xFF,  # Common terminator
                    '00': 0x00,  # NULL
                    '01': 0x01,  # Structure
                    '02': 0x02,  # Structure
                    '06': 0x06,  # Value
                    '09': 0x09,  # String
                }

                for name, byte_val in patterns.items():
                    count = hex_bytes.count(bytes([byte_val]))
                    print(f"  {name}: {count} times")

                # Estimate record count
                if bytes([0x09, 0x0c]) in hex_bytes:
                    estimate = hex_bytes.count(bytes([0x09, 0x0c]))
                    print(f"\nEstimated records (based on 09 0C count): ~{estimate}")

                return

            except ValueError as e:
                print(f"Error: {e}")
                return

if __name__ == '__main__':
    import sys
    cfg_file = sys.argv[1] if len(sys.argv) > 1 else 'test/test2.cfg'
    debug_buffer(cfg_file)
