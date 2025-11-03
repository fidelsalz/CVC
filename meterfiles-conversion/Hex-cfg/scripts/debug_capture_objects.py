#!/usr/bin/env python3
"""
Debug Capture Objects - Analyze what addresses are in them
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

def analyze_capture_objects(cfg_file: str) -> None:
    """Analyze Capture Objects structure."""
    cfg_path = Path(cfg_file)

    with open(cfg_path, 'r') as f:
        cfg_data = json.load(f)

    profile_num = 0

    # Find ProfileGeneric templates
    for template_idx, template in enumerate(cfg_data):
        template_name = template.get('TemplateName', '')

        if 'ProfileGeneric=' not in template_name:
            continue

        profile_num += 1
        items = template.get('DataItems', [])

        print(f"\n{'='*70}")
        print(f"Profile {profile_num}: {template_name}")
        print(f"{'='*70}")

        # Find Capture Objects (FF03)
        for item in items:
            item_id = item.get('ID', '')
            if 'FF03' not in item_id:
                continue

            capture_hex = item.get('Value', '')
            if not capture_hex:
                print("  No Capture Objects data")
                continue

            print(f"\nCapture Objects hex (first 400 chars):")
            print(f"  {capture_hex[:400]}...")

            try:
                hex_bytes = bytes.fromhex(capture_hex)
                print(f"\nTotal bytes: {len(hex_bytes)}")

                # Look for 09 06 patterns
                pattern = bytes([0x09, 0x06])
                count = hex_bytes.count(pattern)
                print(f"Pattern 09 06 found: {count} times")

                # Extract addresses manually
                addresses = []
                pos = 0
                while pos < len(hex_bytes):
                    if pos + 1 < len(hex_bytes) and hex_bytes[pos] == 0x09 and hex_bytes[pos+1] == 0x06:
                        pos += 2
                        if pos + 6 <= len(hex_bytes):
                            addr_bytes = hex_bytes[pos:pos+6]
                            addr_hex = addr_bytes.hex().upper()
                            addresses.append(addr_hex)
                            pos += 6
                        else:
                            break
                    else:
                        pos += 1

                print(f"\nExtracted {len(addresses)} addresses:")
                for i, addr in enumerate(addresses):
                    print(f"  {i+1}. {addr}")

                if len(addresses) == 0:
                    print("\nNo 09 06 patterns found. Looking for other patterns...")
                    # Try looking at structure
                    print(f"First 100 bytes: {hex_bytes[:100].hex()}")

            except Exception as e:
                print(f"Error: {e}")

        if profile_num >= 2:  # Just first 2 profiles
            break

if __name__ == '__main__':
    cfg_file = sys.argv[1] if len(sys.argv) > 1 else 'test/test1.cfg'
    analyze_capture_objects(cfg_file)
