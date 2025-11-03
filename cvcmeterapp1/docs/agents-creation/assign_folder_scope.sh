#!/bin/bash

# Script to assign folder scopes to agent users using setfacl
# hexagonagent1 -> hexagon_readings/
# portsagent -> ports/
# adaptersagent -> adapters/
# infraagent -> infrastructure/
# orchestrator -> orchestrator/ (+ access to all other folders)

set -e  # Exit on error

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Assigning Folder Scopes with setfacl ==="
echo ""

# hexagonagent1 - Full access to hexagon_readings, read-access to ports & infrastructure
echo "Setting permissions for hexagonagent1..."
if [ -d "hexagon_readings" ]; then
    setfacl -R -m u:hexagonagent1:rwx hexagon_readings/
    echo "  ✓ hexagon_readings: rwx"
fi
if [ -d "ports" ]; then
    setfacl -R -m u:hexagonagent1:rx ports/
    echo "  ✓ ports: rx"
fi
if [ -d "infrastructure" ]; then
    setfacl -R -m u:hexagonagent1:rx infrastructure/
    echo "  ✓ infrastructure: rx"
fi
echo ""

# portsagent - Full access to ports
echo "Setting permissions for portsagent..."
if [ -d "ports" ]; then
    setfacl -R -m u:portsagent:rwx ports/
    echo "  ✓ ports: rwx"
fi
echo ""

# adaptersagent - Full access to adapters, read-access to infrastructure
echo "Setting permissions for adaptersagent..."
if [ -d "adapters" ]; then
    setfacl -R -m u:adaptersagent:rwx adapters/
    echo "  ✓ adapters: rwx"
fi
if [ -d "infrastructure" ]; then
    setfacl -R -m u:adaptersagent:rx infrastructure/
    echo "  ✓ infrastructure: rx"
fi
echo ""

# infraagent - Full access to infrastructure
echo "Setting permissions for infraagent..."
if [ -d "infrastructure" ]; then
    setfacl -R -m u:infraagent:rwx infrastructure/
    echo "  ✓ infrastructure: rwx"
fi
echo ""

# orchestrator - Full access to orchestrator, read-access to all other folders
echo "Setting permissions for orchestrator..."
if [ -d "orchestrator" ]; then
    setfacl -R -m u:orchestrator:rwx orchestrator/
    echo "  ✓ orchestrator: rwx"
fi
if [ -d "hexagon_readings" ]; then
    setfacl -R -m u:orchestrator:rwx hexagon_readings/
    echo "  ✓ hexagon_readings: rwx"
fi
if [ -d "hexagon_metering" ]; then
    setfacl -R -m u:orchestrator:rwx hexagon_metering/
    echo "  ✓ hexagon_metering: rwx"
fi
if [ -d "ports" ]; then
    setfacl -R -m u:orchestrator:rx ports/
    echo "  ✓ ports: rx"
fi
if [ -d "adapters" ]; then
    setfacl -R -m u:orchestrator:rwx adapters/
    echo "  ✓ adapters: rwx"
fi
if [ -d "infrastructure" ]; then
    setfacl -R -m u:orchestrator:rx infrastructure/
    echo "  ✓ infrastructure: rx"
fi
echo ""

echo "=== Permissions Assigned ==="
echo ""
echo "Verification:"
echo ""
echo "hexagonagent1 access:"
getfacl hexagon_readings/ 2>/dev/null | grep hexagonagent1 || echo "  ⚠️  No ACL set"
echo ""
echo "portsagent access:"
getfacl ports/ 2>/dev/null | grep portsagent || echo "  ⚠️  No ACL set"
echo ""
echo "adaptersagent access:"
getfacl adapters/ 2>/dev/null | grep adaptersagent || echo "  ⚠️  No ACL set"
echo ""
echo "infraagent access:"
getfacl infrastructure/ 2>/dev/null | grep infraagent || echo "  ⚠️  No ACL set"
echo ""
echo "orchestrator access:"
getfacl orchestrator/ 2>/dev/null | grep orchestrator || echo "  ⚠️  No ACL set"
