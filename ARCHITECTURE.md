# Network Architecture Deep Dive

## Design Philosophy

This network simulates a production ISP backbone using industry-standard protocols and design patterns employed by hyperscale networks (Meta, Google, AWS).

## Three-Tier Transport Architecture

### Primary Path: MPLS Label Switching
```
Client_A → PE1 → [MPLS Core] → PE2 → Client_B
           ↓                      ↓
        Push Label            Pop Label
```

**Why MPLS?**
- **Speed**: Label lookup is faster than IP routing table lookups
- **Traffic Engineering**: Explicit paths independent of IP routing
- **Scalability**: Core routers don't need full routing tables
- **QoS**: Built-in support for traffic classes

**Implementation:**
- LDP (Label Distribution Protocol) automatically distributes labels
- Core router (P1) only switches labels, never looks at IP headers
- Edge routers (PE1, PE2) push/pop labels at network boundaries

### Backup Path: GRE Tunnel
```
Client_A → PE1 → [GRE Tunnel] → PE2 → Client_B
           ↓                      ↓
      Encapsulate IP         Decapsulate IP
```

**Why GRE?**
- **Simplicity**: Works over any IP network
- **Flexibility**: Can carry any protocol (IP, IPv6, MPLS)
- **Disaster Recovery**: Bypasses failed MPLS infrastructure
- **Vendor Neutral**: Supported by all major router vendors

**Implementation:**
- Point-to-point tunnel between PE1 (1.1.1.1) and PE2 (3.3.3.3)
- Tunnel IPs: 192.168.100.1/30 and 192.168.100.2/30
- Administrative Distance: 250 (only used when MPLS fails)
- Automatic failover via routing metric manipulation

### Fallback Path: Native IP Routing
```
Client_A → PE1 → P1 → PE2 → Client_B
           ↓              ↓
      ISIS Routing   ISIS Routing
```

**When Used:**
- Both MPLS and GRE have failed
- During initial network convergence
- Debugging and troubleshooting

## Protocol Stack Breakdown

### Layer 1: Physical (Containerlab)
- Virtual Ethernet links between containers
- Simulates fiber optic connections in real networks

### Layer 2: Data Link
- Standard Ethernet framing
- No VLANs or 802.1Q in this design (simplified)

### Layer 2.5: MPLS
- **Protocol**: LDP (Label Distribution Protocol)
- **Function**: Distributes labels for IP prefixes
- **Benefit**: Creates label-switched paths (LSPs) through core

### Layer 3: Network (ISIS + BGP)

#### ISIS (Interior Gateway Protocol)
- **Purpose**: Router discovery and reachability
- **Type**: Link-state protocol (like OSPF but more scalable)
- **Level**: Level-2 only (inter-area routing)
- **Metric**: Wide metrics for large networks

**Why ISIS over OSPF?**
- Better scalability in massive networks
- Faster convergence
- Simpler configuration for MPLS networks
- Used by most Tier-1 ISPs

#### BGP (Border Gateway Protocol)
- **Type**: iBGP (Internal BGP within AS 65000)
- **Purpose**: Customer route distribution
- **Peering**: PE1 ↔ PE2 (loopback to loopback)
- **Design**: BGP-free core (P1 doesn't run BGP)

**BGP-Free Core Benefits:**
- Core routers have minimal state
- Faster convergence
- Better scalability
- Reduced memory requirements

### Layer 4: Transport
- TCP for BGP sessions
- UDP for LDP discovery

## Automated Remediation Logic

### Detection Phase
```python
1. Measure packet loss (10 pings)
2. If loss > 5%: TRIGGER REMEDIATION
3. Check GRE tunnel availability
```

### Remediation Phase
```python
1. Log failure event with timestamp
2. Verify GRE tunnel is operational
3. Inject static routes via GRE with AD=50
   (Lower than MPLS default, higher than connected)
4. Wait for convergence (3 seconds)
5. Re-measure packet loss
6. Log success/failure
```

### Route Preference Order
```
1. Connected interfaces (AD=0)
2. Static routes via GRE (AD=50) ← Remediation injects here
3. ISIS routes (AD=115)
4. BGP routes (AD=200)
5. Backup GRE routes (AD=250) ← Default GRE backup
```

## Failure Scenarios

### Scenario 1: Single Link Failure
- **Failure**: PE1 ↔ P1 link down
- **Detection**: ISIS adjacency lost
- **Recovery**: Traffic reroutes via ISIS to PE1 → P1 → PE2
- **Impact**: < 1 second

### Scenario 2: Core Router Failure
- **Failure**: P1 completely down
- **Detection**: Packet loss > 5%
- **Recovery**: Automated GRE failover
- **Impact**: 3-5 seconds

### Scenario 3: MPLS Control Plane Failure
- **Failure**: LDP sessions fail but IP routing works
- **Detection**: Labels disappear from forwarding table
- **Recovery**: Falls back to IP routing via ISIS
- **Impact**: Minimal (transparent to clients)

## Real-World Parallels

### Meta's Backbone
- Uses similar ISIS + BGP + MPLS design
- Massive scale (100,000+ routers)
- This lab demonstrates the same principles

### AWS Direct Connect
- Customer connections terminate on PE routers
- BGP for route exchange
- MPLS for internal transport

### Google's B4 Network
- Software-defined traffic engineering
- MPLS for explicit paths
- Centralized control plane

## Key Metrics

### Convergence Times
- ISIS: < 1 second
- LDP: 2-5 seconds
- BGP: 5-10 seconds
- GRE Failover: 3-5 seconds

### Scalability
- This design scales to:
  - 10,000+ edge routers
  - 1,000+ core routers
  - Millions of customer routes

## Interview Talking Points

1. **"Why BGP-free core?"**
   - Reduces state in core routers
   - Faster convergence
   - Better scalability
   - Industry standard for large networks

2. **"Why ISIS over OSPF?"**
   - Better scalability
   - Simpler MPLS integration
   - Faster convergence
   - Used by most Tier-1 ISPs

3. **"How does automated remediation work?"**
   - Monitors packet loss continuously
   - Detects degradation (>5% loss)
   - Automatically fails over to GRE
   - Logs all actions for audit

4. **"What's the difference between MPLS and GRE?"**
   - MPLS: Label switching, requires LDP, faster
   - GRE: IP encapsulation, works anywhere, simpler
   - MPLS for primary, GRE for backup

5. **"How would you scale this?"**
   - Add more PE routers (horizontal scaling)
   - Add more core routers (redundancy)
   - Implement route reflectors for BGP
   - Use segment routing instead of LDP
