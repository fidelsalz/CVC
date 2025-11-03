#!/usr/bin/env python3
"""
Debug Buffer Structure - Analyze profile buffer hex content

Examines the actual structure of profile buffers to understand
how they're encoded and what patterns to look for.

Usage:
    python debug_buffer.py test/test1.cfg
"""

import sys
import json
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def analyze_buffer(cfg_file: str) -> None:
    """Analyze buffer structure."""
    cfg_path = Path(cfg_file)

    if not cfg_path.exists():
        print(f"File not found: {cfg_file}")
        return

    # Load CFG
    with open(cfg_path, 'r', encoding='utf-8') as f:
        cfg_data = json.load(f)

    print(f"\n{'='*70}")
    print(f"Buffer Structure Analysis")
    print(f"{'='*70}\n")

    profile_num = 0

    # Find all ProfileGeneric templates
    for template_idx, template in enumerate(cfg_data):
        template_name = template.get('TemplateName', '')

        if 'ProfileGeneric=' not in template_name:
            continue

        profile_num += 1
        items = template.get('DataItems', [])

        print(f"\nProfile {profile_num}: {template_name}")
        print(f"  Items in template: {len(items)}")

        # Find largest buffer
        for item in items:
            name = item.get('Name', '')
            buffer_hex = item.get('Value', '')

            if buffer_hex and len(buffer_hex) > 100:
                print(f"\n  Item: {name[:60]}...")
                print(f"  Buffer size: {len(buffer_hex)} hex chars ({len(buffer_hex)//2} bytes)")

                # Show first 200 chars of hex
                first_hex = buffer_hex[:200]
                print(f"  First 100 bytes (hex): {first_hex}")

                # Convert to bytes and show
                try:
                    hex_bytes = bytes.fromhex(buffer_hex)

                    print(f"\n  First 50 bytes (decimal): {[hex(b) for b in hex_bytes[:50]]}")

                    # Look for patterns
                    print(f"\n  Pattern Analysis:")

                    # Check for common DLMS type markers
                    type_markers = {
                        0x01: "Array/Structure",
                        0x02: "Structure",
                        0x06: "Double-long unsigned (32-bit)",
                        0x09: "Octet String",
                        0x0A: "Long Octet String",
                        0x12: "Long unsigned (16-bit)",
                    }

                    # Count occurrences
                    counts = {}
                    for byte_val in hex_bytes:
                        counts[byte_val] = counts.get(byte_val, 0) + 1

                    print(f"  Most common bytes:")
                    for byte_val, count in sorted(counts.items(), key=lambda x: x[1], reverse=True)[:10]:
                        desc = type_markers.get(byte_val, "")
                        print(f"    {hex(byte_val)}: {count} times {f'({desc})' if desc else ''}")

                    # Look for timestamp patterns (07E9 = year 2025)
                    if b'\x07\xe9' in hex_bytes:
                        pos = hex_bytes.find(b'\x07\xe9')
                        print(f"\n  Found year 2025 (07E9) at byte offset {pos}")
                        context = hex_bytes[max(0, pos-4):min(len(hex_bytes), pos+20)]
                        print(f"    Context: {context.hex()}")

                    # Look for repeating patterns
                    print(f"\n  Looking for record boundaries...")
                    # Count 09 0C patterns (octet string of length 12 - common for timestamps)
                    pattern = bytes([0x09, 0x0c])
                    count = hex_bytes.count(pattern)
                    print(f"    Pattern 09 0C found: {count} times")

                    pattern = bytes([0x02, 0x09])
                    count = hex_bytes.count(pattern)
                    print(f"    Pattern 02 09 found: {count} times")

                    pattern = bytes([0x06])
                    count = hex_bytes.count(pattern)
                    print(f"    Type 06 (32-bit int) found: {count} times")

                    # Sample analysis - show 3 potential records
                    print(f"\n  Sample hex sequences (looking for patterns):")
                    for i in range(0, min(500, len(hex_bytes)), 50):
                        chunk = hex_bytes[i:i+50]
                        print(f"    Offset {i:4d}: {chunk.hex()}")

                except ValueError as e:
                    print(f"  Error: {e}")


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Analyze profile buffer structure",
    )

    parser.add_argument('cfg_file', help='Path to CFG file')

    args = parser.parse_args()
    analyze_buffer(args.cfg_file)


if __name__ == '__main__':
    main()
