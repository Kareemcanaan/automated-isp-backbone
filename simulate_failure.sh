#!/bin/bash
# Simulate MPLS Core Failure
# This script demonstrates the automated remediation capability

echo "=========================================="
echo "MPLS Core Failure Simulation"
echo "=========================================="
echo ""
echo "This will simulate a catastrophic MPLS failure by:"
echo "  1. Shutting down the P1 core router"
echo "  2. Triggering automatic GRE failover"
echo "  3. Demonstrating disaster recovery"
echo ""
read -p "Press Enter to begin failure simulation..."

# Baseline check
echo ""
echo "[BASELINE] Testing connectivity before failure..."
docker exec clab-meta-backbone-client_a ping -c 3 10.2.2.1 | grep "packet loss"

# Simulate failure
echo ""
echo "[FAILURE] Shutting down P1 core router..."
docker exec clab-meta-backbone-p1 ip link set eth1 down
docker exec clab-meta-backbone-p1 ip link set eth2 down

echo "[FAILURE] MPLS core is now DOWN"
sleep 2

# Check impact
echo ""
echo "[IMPACT] Testing connectivity during failure..."
docker exec clab-meta-backbone-client_a ping -c 5 -W 2 10.2.2.1 | grep "packet loss"

# Run automated remediation
echo ""
echo "[REMEDIATION] Running automated network validator..."
python3 network_validator.py

# Verify recovery
echo ""
echo "[RECOVERY] Testing connectivity after remediation..."
docker exec clab-meta-backbone-client_a ping -c 5 10.2.2.1 | grep "packet loss"

echo ""
echo "=========================================="
echo "Failure Simulation Complete"
echo "=========================================="
echo ""
echo "To restore MPLS core:"
echo "  docker exec clab-meta-backbone-p1 ip link set eth1 up"
echo "  docker exec clab-meta-backbone-p1 ip link set eth2 up"
echo ""
