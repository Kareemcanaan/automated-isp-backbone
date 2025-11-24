# Quick Reference Card

## One-Command Deploy
```bash
sudo containerlab deploy -t backbone.clab.yml && sleep 30 && ./setup_gre.sh && python3 network_validator.py
```

## Essential Commands

### Deployment
```bash
# Deploy network
sudo containerlab deploy -t backbone.clab.yml

# Setup GRE tunnels
./setup_gre.sh

# Run validation
python3 network_validator.py

# Simulate failure
./simulate_failure.sh

# Cleanup
sudo containerlab destroy -t backbone.clab.yml
```

### Router Access
```bash
# Access router CLI
docker exec -it clab-meta-backbone-pe1 vtysh

# Run single command
docker exec clab-meta-backbone-pe1 vtysh -c "show ip bgp summary"
```

### Verification Commands

#### BGP
```bash
docker exec clab-meta-backbone-pe1 vtysh -c "show ip bgp summary"
docker exec clab-meta-backbone-pe1 vtysh -c "show ip bgp neighbors"
docker exec clab-meta-backbone-pe1 vtysh -c "show ip bgp"
```

#### ISIS
```bash
docker exec clab-meta-backbone-pe1 vtysh -c "show isis neighbor"
docker exec clab-meta-backbone-pe1 vtysh -c "show isis database"
docker exec clab-meta-backbone-pe1 vtysh -c "show isis topology"
```

#### MPLS
```bash
docker exec clab-meta-backbone-pe1 vtysh -c "show mpls ldp neighbor"
docker exec clab-meta-backbone-pe1 vtysh -c "show mpls ldp binding"
docker exec clab-meta-backbone-p1 vtysh -c "show mpls table"
```

#### GRE Tunnel
```bash
docker exec clab-meta-backbone-pe1 ip tunnel show
docker exec clab-meta-backbone-pe1 ip -s tunnel show
docker exec clab-meta-backbone-pe1 ping -c 2 192.168.100.2
```

#### Routing
```bash
docker exec clab-meta-backbone-pe1 vtysh -c "show ip route"
docker exec clab-meta-backbone-pe1 ip route show
```

#### Connectivity
```bash
# Ping from Client A to Client B
docker exec clab-meta-backbone-client_a ping -c 4 10.2.2.1

# Traceroute
docker exec clab-meta-backbone-client_a traceroute -n 10.2.2.1

# Continuous ping
docker exec clab-meta-backbone-client_a ping 10.2.2.1
```

## Troubleshooting

### Containers not starting
```bash
# Check Docker
sudo systemctl status docker

# View logs
docker logs clab-meta-backbone-pe1

# Restart container
docker restart clab-meta-backbone-pe1
```

### Protocols not converging
```bash
# Check interfaces
docker exec clab-meta-backbone-pe1 vtysh -c "show interface brief"

# Check ISIS detail
docker exec clab-meta-backbone-pe1 vtysh -c "show isis neighbor detail"

# Check LDP discovery
docker exec clab-meta-backbone-pe1 vtysh -c "show mpls ldp discovery"

# Check BGP detail
docker exec clab-meta-backbone-pe1 vtysh -c "show ip bgp neighbors 3.3.3.3"
```

### No connectivity
```bash
# Check routing table
docker exec clab-meta-backbone-pe1 vtysh -c "show ip route"

# Check BGP routes
docker exec clab-meta-backbone-pe1 vtysh -c "show ip bgp"

# Check client routing
docker exec clab-meta-backbone-client_a ip route

# Check ARP
docker exec clab-meta-backbone-client_a ip neigh
```

### GRE tunnel issues
```bash
# Check tunnel interface
docker exec clab-meta-backbone-pe1 ip link show tun0

# Check tunnel stats
docker exec clab-meta-backbone-pe1 ip -s tunnel show

# Test tunnel connectivity
docker exec clab-meta-backbone-pe1 ping -c 2 192.168.100.2

# Check tunnel routes
docker exec clab-meta-backbone-pe1 ip route show dev tun0
```

## Manual Failover Testing

### Break MPLS Core
```bash
# Shutdown P1 interfaces
docker exec clab-meta-backbone-p1 ip link set eth1 down
docker exec clab-meta-backbone-p1 ip link set eth2 down

# Verify impact
docker exec clab-meta-backbone-client_a ping -c 5 10.2.2.1

# Run remediation
python3 network_validator.py

# Restore
docker exec clab-meta-backbone-p1 ip link set eth1 up
docker exec clab-meta-backbone-p1 ip link set eth2 up
```

### Break Single Link
```bash
# Shutdown PE1-P1 link
docker exec clab-meta-backbone-pe1 ip link set eth2 down

# Check ISIS
docker exec clab-meta-backbone-pe1 vtysh -c "show isis neighbor"

# Restore
docker exec clab-meta-backbone-pe1 ip link set eth2 up
```

### Manual GRE Activation
```bash
# Lower GRE route AD to prefer it
docker exec clab-meta-backbone-pe1 vtysh -c "conf t" -c "ip route 10.2.2.0/24 192.168.100.2 50" -c "end"
docker exec clab-meta-backbone-pe2 vtysh -c "conf t" -c "ip route 10.1.1.0/24 192.168.100.1 50" -c "end"

# Verify routing
docker exec clab-meta-backbone-pe1 vtysh -c "show ip route 10.2.2.0/24"

# Test
docker exec clab-meta-backbone-client_a traceroute -n 10.2.2.1
```

## Performance Testing

### Bandwidth Test
```bash
# Install iperf3
docker exec clab-meta-backbone-client_a apk add iperf3
docker exec clab-meta-backbone-client_b apk add iperf3

# Start server on Client B
docker exec -d clab-meta-backbone-client_b iperf3 -s

# Run test from Client A
docker exec clab-meta-backbone-client_a iperf3 -c 10.2.2.1 -t 10
```

### Latency Test
```bash
# Measure RTT
docker exec clab-meta-backbone-client_a ping -c 100 10.2.2.1 | tail -1
```

### Packet Capture
```bash
# Capture on PE1 backbone interface
docker exec clab-meta-backbone-pe1 tcpdump -i eth2 -w /tmp/capture.pcap

# View MPLS labels
docker exec clab-meta-backbone-pe1 tcpdump -i eth2 -v mpls
```

## Configuration Backup

### Save Running Config
```bash
# PE1
docker exec clab-meta-backbone-pe1 vtysh -c "write memory"

# Copy config out
docker cp clab-meta-backbone-pe1:/etc/frr/frr.conf ./backup-pe1.conf
```

### Restore Config
```bash
# Copy config in
docker cp ./backup-pe1.conf clab-meta-backbone-pe1:/etc/frr/frr.conf

# Restart FRR
docker exec clab-meta-backbone-pe1 supervisorctl restart all
```

## Monitoring

### Watch BGP Status
```bash
watch -n 2 'docker exec clab-meta-backbone-pe1 vtysh -c "show ip bgp summary"'
```

### Watch ISIS Neighbors
```bash
watch -n 2 'docker exec clab-meta-backbone-pe1 vtysh -c "show isis neighbor"'
```

### Continuous Connectivity Check
```bash
while true; do
    docker exec clab-meta-backbone-client_a ping -c 1 -W 1 10.2.2.1 > /dev/null 2>&1
    if [ $? -eq 0 ]; then
        echo "$(date): ✅ Connectivity OK"
    else
        echo "$(date): ❌ Connectivity FAILED"
    fi
    sleep 1
done
```

## Key IP Addresses

| Device    | Interface | IP Address        | Purpose                |
|-----------|-----------|-------------------|------------------------|
| Client A  | eth1      | 10.1.1.1/24       | Customer endpoint      |
| PE1       | eth1      | 10.1.1.2/24       | Client A connection    |
| PE1       | eth2      | 10.0.12.1/30      | Backbone to P1         |
| PE1       | lo        | 1.1.1.1/32        | Loopback (BGP/LDP)     |
| PE1       | tun0      | 192.168.100.1/30  | GRE tunnel             |
| P1        | eth1      | 10.0.12.2/30      | Backbone to PE1        |
| P1        | eth2      | 10.0.23.1/30      | Backbone to PE2        |
| P1        | lo        | 2.2.2.2/32        | Loopback (LDP)         |
| PE2       | eth2      | 10.0.23.2/30      | Backbone to P1         |
| PE2       | eth1      | 10.2.2.2/24       | Client B connection    |
| PE2       | lo        | 3.3.3.3/32        | Loopback (BGP/LDP)     |
| PE2       | tun0      | 192.168.100.2/30  | GRE tunnel             |
| Client B  | eth1      | 10.2.2.1/24       | Customer endpoint      |

## Protocol Details

| Protocol | Purpose              | Routers    | Key Config                    |
|----------|----------------------|------------|-------------------------------|
| ISIS     | IGP routing          | PE1, P1, PE2 | Level-2, wide metrics       |
| LDP      | MPLS label dist      | PE1, P1, PE2 | Router-ID = loopback        |
| BGP      | Customer routes      | PE1, PE2   | iBGP, AS 65000                |
| GRE      | Backup tunnel        | PE1, PE2   | Mode gre, AD=250              |

## Administrative Distances

| Route Type           | AD  | Usage                          |
|----------------------|-----|--------------------------------|
| Connected            | 0   | Direct interfaces              |
| Static (remediation) | 50  | GRE failover (injected)        |
| ISIS                 | 115 | Normal IGP routing             |
| BGP                  | 200 | Customer routes                |
| Static (backup)      | 250 | GRE backup (pre-configured)    |

## Demo Script (5 minutes)

```bash
# 1. Deploy (30 seconds)
sudo containerlab deploy -t backbone.clab.yml
sleep 30
./setup_gre.sh

# 2. Show normal operation (1 minute)
python3 network_validator.py
docker exec clab-meta-backbone-client_a traceroute -n 10.2.2.1

# 3. Show protocol details (1 minute)
docker exec clab-meta-backbone-pe1 vtysh -c "show ip bgp summary"
docker exec clab-meta-backbone-p1 vtysh -c "show mpls table"

# 4. Simulate failure (2 minutes)
./simulate_failure.sh

# 5. Cleanup (30 seconds)
sudo containerlab destroy -t backbone.clab.yml
```

## Interview Soundbites

**"What protocols did you use?"**
> "ISIS for IGP, MPLS with LDP for label switching, iBGP for route distribution, and GRE for disaster recovery tunneling."

**"How does failover work?"**
> "My Python script monitors packet loss. When it exceeds 5%, it automatically injects static routes via the GRE tunnel with a lower AD, forcing traffic to fail over in under 5 seconds."

**"Why BGP-free core?"**
> "Scalability. The core router only switches MPLS labels—no BGP state, no full routing table. This is how Tier-1 ISPs scale to massive networks."

**"What's the most complex part?"**
> "The automated remediation. It's not just monitoring—it's actively fixing problems by manipulating routing tables in real-time."
