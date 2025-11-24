# Deployment Guide

## Step-by-Step Setup

### 1. Install Prerequisites

#### Install Docker
```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Verify
docker --version
```

#### Install Containerlab
```bash
bash -c "$(curl -sL https://get.containerlab.dev)"

# Verify
containerlab version
```

### 2. Deploy the Network

```bash
# Clone or navigate to project directory
cd automated-isp-backbone

# Deploy the topology
sudo containerlab deploy -t backbone.clab.yml

# Expected output:
# +---+-------------------------+--------------+---------------------+
# | # |          Name           |     Kind     |       Image         |
# +---+-------------------------+--------------+---------------------+
# | 1 | clab-meta-backbone-pe1  | linux        | frrouting/frr:v8.5.0|
# | 2 | clab-meta-backbone-p1   | linux        | frrouting/frr:v8.5.0|
# | 3 | clab-meta-backbone-pe2  | linux        | frrouting/frr:v8.5.0|
# | 4 | clab-meta-backbone-client_a | linux    | alpine:latest       |
# | 5 | clab-meta-backbone-client_b | linux    | alpine:latest       |
# +---+-------------------------+--------------+---------------------+
```

### 3. Wait for Protocol Convergence

```bash
# Wait 30-60 seconds for:
# - ISIS to form adjacencies
# - MPLS LDP to establish sessions
# - BGP to peer and exchange routes

sleep 30
```

### 4. Setup GRE Backup Tunnels

```bash
# Make script executable
chmod +x setup_gre.sh

# Deploy GRE tunnels
./setup_gre.sh

# Expected output:
# ✅ GRE Tunnel: PE1 <-> PE2 is UP
```

### 5. Run Validation

```bash
# Run validation with automated remediation
python3 network_validator.py
```

### 6. Test Disaster Recovery (Optional)

```bash
# Simulate MPLS core failure and watch automated failover
chmod +x simulate_failure.sh
./simulate_failure.sh
```

### 7. Manual Verification (Optional)

```bash
# Access router CLI
docker exec -it clab-meta-backbone-pe1 vtysh

# Inside vtysh:
show isis neighbor
show mpls ldp neighbor
show ip bgp summary
show mpls table
exit
```

### 6. Test Connectivity

```bash
# Ping from Client A to Client B
docker exec clab-meta-backbone-client_a ping -c 4 10.2.2.1

# Traceroute to see the path
docker exec clab-meta-backbone-client_a traceroute -n 10.2.2.1
```

## Troubleshooting

### Containers not starting
```bash
# Check Docker status
sudo systemctl status docker

# View container logs
docker logs clab-meta-backbone-pe1
```

### Protocols not converging
```bash
# Check ISIS
docker exec clab-meta-backbone-pe1 vtysh -c "show isis neighbor detail"

# Check interfaces
docker exec clab-meta-backbone-pe1 vtysh -c "show interface brief"

# Check MPLS
docker exec clab-meta-backbone-pe1 vtysh -c "show mpls ldp discovery"
```

### No connectivity
```bash
# Check routing table
docker exec clab-meta-backbone-pe1 vtysh -c "show ip route"

# Check BGP routes
docker exec clab-meta-backbone-pe1 vtysh -c "show ip bgp"

# Verify client routing
docker exec clab-meta-backbone-client_a ip route
```

## Cleanup

```bash
# Destroy the lab
sudo containerlab destroy -t backbone.clab.yml

# Remove all artifacts
sudo rm -rf clab-meta-backbone/
```

## Advanced: Adding GRE Tunnel

To add a GRE backup tunnel between PE1 and PE2:

```bash
# On PE1
docker exec clab-meta-backbone-pe1 ip tunnel add tun0 mode gre remote 3.3.3.3 local 1.1.1.1
docker exec clab-meta-backbone-pe1 ip addr add 192.168.100.1/30 dev tun0
docker exec clab-meta-backbone-pe1 ip link set tun0 up

# On PE2
docker exec clab-meta-backbone-pe2 ip tunnel add tun0 mode gre remote 1.1.1.1 local 3.3.3.3
docker exec clab-meta-backbone-pe2 ip addr add 192.168.100.2/30 dev tun0
docker exec clab-meta-backbone-pe2 ip link set tun0 up

# Verify
docker exec clab-meta-backbone-pe1 ping -c 2 192.168.100.2
```

## Performance Testing

```bash
# Install iperf3 in clients
docker exec clab-meta-backbone-client_a apk add iperf3
docker exec clab-meta-backbone-client_b apk add iperf3

# Start server on Client B
docker exec -d clab-meta-backbone-client_b iperf3 -s

# Run test from Client A
docker exec clab-meta-backbone-client_a iperf3 -c 10.2.2.1 -t 10
```
