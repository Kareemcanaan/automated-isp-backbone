# Automated ISP Backbone Simulation

A production-grade network simulation demonstrating BGP/MPLS traffic engineering with automated validation - mimicking real-world ISP backbone architecture.

## Architecture Overview

```
Client_A <---> PE1 (Edge) <---> P1 (Core) <---> PE2 (Edge) <---> Client_B
```

### Protocol Stack
- **Layer 3 (Routing)**: ISIS - Interior Gateway Protocol for router discovery
- **Layer 2.5 (Transport)**: MPLS/LDP - Label switching for high-speed core forwarding
- **Layer 4 (Overlay)**: iBGP - Internal BGP for customer route distribution
- **Disaster Recovery**: GRE Tunnel - Automated failover when MPLS degrades

### Design Principles
- **BGP-Free Core**: Core router (P1) only switches MPLS labels, doesn't run BGP
- **Scalable Architecture**: ISIS + MPLS design used by hyperscale networks
- **Automated Validation**: Python-based health checks and path verification

## Prerequisites

### Platform
- **Linux** (Ubuntu 20.04+, Debian 11+, RHEL 8+) - Recommended
- **Windows with WSL2** - Supported (run commands in WSL2, not PowerShell)
- **macOS** - Not supported (use Linux VM or cloud instance)

### Software
- Docker 20.10+
- Containerlab 0.40+ (`bash -c "$(curl -sL https://get.containerlab.dev)"`)
- Python 3.8+
- Bash 4.0+
- Root/sudo access

See [PLATFORM_REQUIREMENTS.md](PLATFORM_REQUIREMENTS.md) for detailed setup instructions.

## Quick Start

```bash
# Deploy the network
sudo containerlab deploy -t backbone.clab.yml

# Wait 30 seconds for protocols to converge
sleep 30

# Setup GRE backup tunnels
chmod +x setup_gre.sh
./setup_gre.sh

# Run automated validation with remediation
python3 network_validator.py

# Test connectivity
docker exec clab-meta-backbone-client_a ping -c 4 10.2.2.1
```

## Network Details

### IP Addressing
- Client A: 10.1.1.1/24 (connected to PE1)
- Client B: 10.2.2.1/24 (connected to PE2)
- PE1 Loopback: 1.1.1.1/32
- P1 Loopback: 2.2.2.2/32
- PE2 Loopback: 3.3.3.3/32

### Backbone Links
- PE1 <-> P1: 10.0.12.0/30
- P1 <-> PE2: 10.0.23.0/30

## Validation & Automated Remediation

The `network_validator.py` script performs:
1. BGP session state verification
2. MPLS label distribution checks
3. GRE tunnel availability checks
4. Traceroute analysis (MPLS vs GRE vs IP)
5. End-to-end connectivity with packet loss measurement
6. **Automated remediation**: If packet loss > 5%, automatically fails over to GRE tunnel

Expected output:
```
✅ PRIMARY PATH ACTIVE: MPLS Transport Validated
✅ BGP Session: Established
✅ MPLS LDP: Active neighbors detected
✅ GRE Backup Tunnel: Operational
✅ End-to-End: Client A -> Client B reachable (0% loss)
```

### Disaster Recovery Demo

Simulate a catastrophic MPLS failure and watch automated remediation:

```bash
chmod +x simulate_failure.sh
./simulate_failure.sh
```

This will:
1. Shut down the MPLS core router (P1)
2. Detect packet loss
3. Automatically fail over to GRE tunnel
4. Restore connectivity without manual intervention

## Manual Verification Commands

```bash
# Check ISIS neighbors
docker exec clab-meta-backbone-pe1 vtysh -c "show isis neighbor"

# Check MPLS LDP
docker exec clab-meta-backbone-pe1 vtysh -c "show mpls ldp neighbor"

# Check BGP status
docker exec clab-meta-backbone-pe1 vtysh -c "show ip bgp summary"

# View MPLS forwarding table
docker exec clab-meta-backbone-p1 vtysh -c "show mpls table"

# Check GRE tunnel
docker exec clab-meta-backbone-pe1 ip -s tunnel show

# Traceroute from client
docker exec clab-meta-backbone-client_a traceroute -n 10.2.2.1

# View routing table
docker exec clab-meta-backbone-pe1 vtysh -c "show ip route"
```

## Cleanup

```bash
sudo containerlab destroy -t backbone.clab.yml
```

## What This Demonstrates

- **Traffic Engineering**: MPLS label switching for efficient core forwarding
- **Routing Protocols**: ISIS for IGP, BGP for overlay
- **Backbone Architecture**: Standard Edge-Core-Edge design with BGP-free core
- **Tunneling Protocols**: MPLS (primary), GRE (backup), IP-in-IP encapsulation
- **Production Engineering**: Automated failure detection and remediation
- **Disaster Recovery**: Automatic failover from MPLS to GRE without manual intervention
- **Observability**: Real-time path analysis and health monitoring

## Project Structure

```
.
├── backbone.clab.yml          # Network topology definition
├── configs/
│   ├── pe1/                   # Edge Router 1 configuration
│   ├── p1/                    # Core Router configuration
│   └── pe2/                   # Edge Router 2 configuration
├── network_validator.py       # Automated validation & remediation
├── setup_gre.sh              # GRE tunnel deployment script
├── simulate_failure.sh       # Disaster recovery demo
├── README.md                 # This file
├── DEPLOYMENT.md             # Detailed setup guide
├── ARCHITECTURE.md           # Deep dive into design decisions
├── NETWORK_DIAGRAM.txt       # Visual topology and protocol flows
├── QUICK_REFERENCE.md        # Command cheat sheet
└── PORTFOLIO_SUMMARY.md      # Interview preparation guide
```

## Why This Project Stands Out

### Beyond Basic Configuration
Most network labs show "I can configure protocols." This demonstrates:
- **System Design**: BGP-free core architecture used by hyperscale networks
- **Production Engineering**: Self-healing automation, not just monitoring
- **Real-World Relevance**: Mirrors Meta/Google/AWS backbone designs

### Automated Remediation (The Key Differentiator)
The validator doesn't just check status—it fixes problems:
```python
if packet_loss > 5%:
    activate_gre_backup()      # Inject static routes
    verify_recovery()          # Measure improvement
    log_incident()             # Audit trail
```

### Complete Documentation
- **ARCHITECTURE.md**: Design philosophy and protocol deep-dive
- **NETWORK_DIAGRAM.txt**: Visual topology with all protocol layers
- **DEPLOYMENT.md**: Step-by-step setup with troubleshooting
- **QUICK_REFERENCE.md**: Command cheat sheet for demos
- **PORTFOLIO_SUMMARY.md**: Interview talking points

## Technologies Used

- **Containerlab**: Network topology orchestration
- **Docker**: Container-based simulation
- **FRRouting (FRR)**: Production-grade routing software
- **Python 3**: Network automation and remediation
- **Linux Networking**: Tunneling, routing, traffic engineering

## License

MIT License - Feel free to use this for learning and portfolio purposes.
