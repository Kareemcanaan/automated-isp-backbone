#!/bin/bash
# GRE Tunnel Setup Script
# Creates backup GRE tunnels between PE routers for disaster recovery

echo "=========================================="
echo "Setting up GRE Backup Tunnels"
echo "=========================================="

# Configure GRE tunnel on PE1
echo "[PE1] Creating GRE tunnel to PE2..."
docker exec clab-meta-backbone-pe1 ip tunnel add tun0 mode gre remote 3.3.3.3 local 1.1.1.1 ttl 255
docker exec clab-meta-backbone-pe1 ip addr add 192.168.100.1/30 dev tun0
docker exec clab-meta-backbone-pe1 ip link set tun0 up

# Configure GRE tunnel on PE2
echo "[PE2] Creating GRE tunnel to PE1..."
docker exec clab-meta-backbone-pe2 ip tunnel add tun0 mode gre remote 1.1.1.1 local 3.3.3.3 ttl 255
docker exec clab-meta-backbone-pe2 ip addr add 192.168.100.2/30 dev tun0
docker exec clab-meta-backbone-pe2 ip link set tun0 up

# Verify tunnel connectivity
echo ""
echo "Verifying GRE tunnel connectivity..."
sleep 2

if docker exec clab-meta-backbone-pe1 ping -c 2 -W 2 192.168.100.2 > /dev/null 2>&1; then
    echo "✅ GRE Tunnel: PE1 <-> PE2 is UP"
else
    echo "⚠️  GRE Tunnel: Connectivity check failed"
fi

# Add backup routes via GRE (high metric)
echo ""
echo "Installing backup routes via GRE tunnel..."
docker exec clab-meta-backbone-pe1 vtysh -c "conf t" -c "ip route 10.2.2.0/24 192.168.100.2 250" -c "end"
docker exec clab-meta-backbone-pe2 vtysh -c "conf t" -c "ip route 10.1.1.0/24 192.168.100.1 250" -c "end"

echo ""
echo "=========================================="
echo "GRE Tunnel Setup Complete"
echo "=========================================="
echo ""
echo "Tunnel Details:"
echo "  PE1 Tunnel IP: 192.168.100.1/30"
echo "  PE2 Tunnel IP: 192.168.100.2/30"
echo "  Mode: GRE (IP-in-IP encapsulation)"
echo "  Status: Backup (AD=250, only used if MPLS fails)"
echo ""
