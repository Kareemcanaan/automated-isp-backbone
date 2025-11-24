#!/usr/bin/env python3
"""
Automated ISP Backbone Validation and Remediation Script
Validates BGP, MPLS, ISIS, GRE, and end-to-end connectivity
Automatically remediates failures by failing over to backup paths
"""

import subprocess
import re
import sys
import time
import json
from datetime import datetime

class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    END = '\033[0m'

def run_command(cmd, capture=True):
    """Execute shell command and return output"""
    try:
        if capture:
            result = subprocess.run(
                cmd, 
                shell=True, 
                capture_output=True, 
                text=True, 
                timeout=10
            )
            return result.stdout + result.stderr
        else:
            subprocess.run(cmd, shell=True, timeout=10)
            return ""
    except subprocess.TimeoutExpired:
        return "TIMEOUT"
    except Exception as e:
        return f"ERROR: {str(e)}"

def print_status(status, message):
    """Print formatted status message"""
    if status == "success":
        print(f"{Colors.GREEN}✅ {message}{Colors.END}")
    elif status == "warning":
        print(f"{Colors.YELLOW}⚠️  {message}{Colors.END}")
    elif status == "error":
        print(f"{Colors.RED}❌ {message}{Colors.END}")
    else:
        print(f"{Colors.BLUE}ℹ️  {message}{Colors.END}")

def check_container_running(container):
    """Verify container is running"""
    output = run_command(f"docker ps --filter name={container} --format '{{{{.Names}}}}'")
    return container in output

def check_isis_neighbors():
    """Validate ISIS adjacencies"""
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}ISIS Neighbor Validation{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")
    
    routers = ['pe1', 'p1', 'pe2']
    all_good = True
    
    for router in routers:
        output = run_command(f'docker exec {router} vtysh -c "show isis neighbor"')
        
        if "Up" in output or "L2" in output:
            neighbor_count = output.count("Up")
            print_status("success", f"{router}: ISIS neighbors UP ({neighbor_count} adjacencies)")
        else:
            print_status("error", f"{router}: No ISIS neighbors detected")
            all_good = False
    
    return all_good

def check_mpls_ldp():
    """Validate MPLS LDP sessions"""
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}MPLS LDP Validation{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")
    
    routers = ['pe1', 'p1', 'pe2']
    all_good = True
    
    for router in routers:
        output = run_command(f'docker exec {router} vtysh -c "show mpls ldp neighbor"')
        
        if "OPERATIONAL" in output or "Up" in output:
            print_status("success", f"{router}: MPLS LDP sessions established")
        else:
            print_status("warning", f"{router}: MPLS LDP not fully operational")
            all_good = False
    
    return all_good

def check_bgp_sessions():
    """Validate BGP peering"""
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}BGP Session Validation{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")
    
    pe_routers = ['pe1', 'pe2']
    all_good = True
    
    for router in pe_routers:
        output = run_command(f'docker exec {router} vtysh -c "show ip bgp summary"')
        
        # Look for established sessions (state will show a number, not "Idle" or "Active")
        if re.search(r'\d+\s+\d+\s+\d+\s+\d+\s+\d+:\d+:\d+', output):
            print_status("success", f"{router}: BGP session Established")
        elif "Established" in output:
            print_status("success", f"{router}: BGP session Established")
        else:
            print_status("error", f"{router}: BGP session NOT established")
            all_good = False
    
    return all_good

def check_mpls_forwarding():
    """Check MPLS forwarding table on core router"""
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}MPLS Forwarding Table (Core Router){Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")
    
    output = run_command('docker exec p1 vtysh -c "show mpls table"')
    
    if "Inbound" in output and "Outbound" in output:
        label_count = output.count("Inbound")
        print_status("success", f"Core router has {label_count} MPLS label bindings")
        return True
    else:
        print_status("warning", "Core router MPLS table may be empty")
        return False

def check_traceroute():
    """Perform traceroute and analyze path"""
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}Path Analysis: Client A -> Client B{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")
    
    output = run_command('docker exec client_a traceroute -n -m 5 10.2.2.1')
    
    print(f"\n{Colors.BLUE}Traceroute Output:{Colors.END}")
    print(output)
    
    # Analyze the path
    if "MPLS" in output.upper() or "label" in output.lower():
        print_status("success", "PRIMARY PATH ACTIVE: MPLS Transport Validated")
        return "mpls"
    elif "10.0.12.2" in output or "10.0.23" in output:
        print_status("success", "Traffic flowing through backbone (IP routing)")
        return "ip"
    else:
        print_status("warning", "Path analysis inconclusive")
        return "unknown"

def check_connectivity():
    """Test end-to-end connectivity with packet loss measurement"""
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}End-to-End Connectivity Test{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")
    
    output = run_command('docker exec clab-meta-backbone-client_a ping -c 10 -W 2 10.2.2.1')
    
    # Extract packet loss percentage
    loss_match = re.search(r'(\d+)% packet loss', output)
    packet_loss = int(loss_match.group(1)) if loss_match else 100
    
    if packet_loss == 0:
        print_status("success", f"Client A -> Client B: 100% reachability (0% loss)")
        return True, packet_loss
    elif packet_loss < 20:
        print_status("warning", f"Client A -> Client B: Degraded ({packet_loss}% loss)")
        return True, packet_loss
    else:
        print_status("error", f"Client A -> Client B: Failed ({packet_loss}% loss)")
        return False, packet_loss

def check_gre_tunnel():
    """Verify GRE tunnel status"""
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}GRE Tunnel Status (Backup Path){Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")
    
    # Check if tunnel interface exists
    output_pe1 = run_command('docker exec clab-meta-backbone-pe1 ip link show tun0')
    output_pe2 = run_command('docker exec clab-meta-backbone-pe2 ip link show tun0')
    
    if "tun0" not in output_pe1 or "tun0" not in output_pe2:
        print_status("warning", "GRE tunnels not configured (run setup_gre.sh)")
        return False
    
    # Check tunnel connectivity
    ping_output = run_command('docker exec clab-meta-backbone-pe1 ping -c 2 -W 2 192.168.100.2')
    
    if "2 packets transmitted, 2 received" in ping_output or "0% packet loss" in ping_output:
        print_status("success", "GRE Tunnel: PE1 <-> PE2 operational")
        return True
    else:
        print_status("error", "GRE Tunnel: Connectivity failed")
        return False

def attempt_remediation(packet_loss):
    """
    Production Engineer Feature: Automated Remediation
    If MPLS path is degraded, fail over to GRE backup tunnel
    """
    print(f"\n{Colors.YELLOW}{'='*60}{Colors.END}")
    print(f"{Colors.YELLOW}AUTOMATED REMEDIATION INITIATED{Colors.END}")
    print(f"{Colors.YELLOW}{'='*60}{Colors.END}")
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print_status("warning", f"[{timestamp}] CRITICAL: Packet loss detected ({packet_loss}%)")
    print_status("info", "Analyzing failure mode...")
    
    # Check if GRE tunnel is available
    gre_available = check_gre_tunnel()
    
    if not gre_available:
        print_status("error", "GRE backup tunnel not available. Manual intervention required.")
        return False
    
    print_status("info", "GRE backup path available. Initiating failover...")
    
    # Lower the administrative distance of GRE routes to prefer them over MPLS
    print_status("info", "Adjusting routing metrics to prefer GRE tunnel...")
    
    cmd_pe1 = 'docker exec clab-meta-backbone-pe1 vtysh -c "conf t" -c "ip route 10.2.2.0/24 192.168.100.2 50" -c "end"'
    cmd_pe2 = 'docker exec clab-meta-backbone-pe2 vtysh -c "conf t" -c "ip route 10.1.1.0/24 192.168.100.1 50" -c "end"'
    
    run_command(cmd_pe1)
    run_command(cmd_pe2)
    
    print_status("success", "Routing tables updated: GRE tunnel now preferred")
    
    # Wait for routes to converge
    time.sleep(3)
    
    # Verify connectivity improved
    print_status("info", "Verifying remediation effectiveness...")
    output = run_command('docker exec clab-meta-backbone-client_a ping -c 5 -W 2 10.2.2.1')
    
    loss_match = re.search(r'(\d+)% packet loss', output)
    new_loss = int(loss_match.group(1)) if loss_match else 100
    
    if new_loss < packet_loss:
        print_status("success", f"REMEDIATION SUCCESSFUL: Packet loss reduced to {new_loss}%")
        print_status("success", "Traffic now flowing via GRE backup tunnel")
        
        # Log the event
        log_entry = {
            "timestamp": timestamp,
            "event": "automatic_failover",
            "trigger": f"packet_loss_{packet_loss}%",
            "action": "gre_tunnel_activation",
            "result": "success",
            "new_loss": f"{new_loss}%"
        }
        
        with open("remediation.log", "a") as f:
            f.write(json.dumps(log_entry) + "\n")
        
        return True
    else:
        print_status("error", f"REMEDIATION FAILED: Packet loss still at {new_loss}%")
        return False

def main():
    """Main validation workflow with automated remediation"""
    print(f"\n{Colors.GREEN}{'='*60}{Colors.END}")
    print(f"{Colors.GREEN}ISP Backbone Network Validator & Remediator{Colors.END}")
    print(f"{Colors.GREEN}{'='*60}{Colors.END}")
    
    # Check if containers are running
    print(f"\n{Colors.BLUE}Checking container status...{Colors.END}")
    containers = ['clab-meta-backbone-pe1', 'clab-meta-backbone-p1', 
                  'clab-meta-backbone-pe2', 'clab-meta-backbone-client_a', 
                  'clab-meta-backbone-client_b']
    
    all_running = True
    for container in containers:
        if check_container_running(container):
            print_status("success", f"{container} is running")
        else:
            print_status("error", f"{container} is NOT running")
            all_running = False
    
    if not all_running:
        print_status("error", "Not all containers are running. Deploy with: sudo containerlab deploy -t backbone.clab.yml")
        sys.exit(1)
    
    # Wait a moment for protocols to stabilize
    print(f"\n{Colors.BLUE}Waiting for protocols to converge...{Colors.END}")
    time.sleep(2)
    
    # Run all checks
    isis_ok = check_isis_neighbors()
    ldp_ok = check_mpls_ldp()
    bgp_ok = check_bgp_sessions()
    mpls_fwd_ok = check_mpls_forwarding()
    gre_ok = check_gre_tunnel()
    path_type = check_traceroute()
    connectivity_ok, packet_loss = check_connectivity()
    
    # Automated remediation logic
    remediation_attempted = False
    if packet_loss > 5 and gre_ok:
        remediation_attempted = True
        remediation_success = attempt_remediation(packet_loss)
        
        # Re-check after remediation
        if remediation_success:
            path_type = check_traceroute()
            connectivity_ok, packet_loss = check_connectivity()
    
    # Final summary
    print(f"\n{Colors.GREEN}{'='*60}{Colors.END}")
    print(f"{Colors.GREEN}Validation Summary{Colors.END}")
    print(f"{Colors.GREEN}{'='*60}{Colors.END}\n")
    
    checks = [
        ("ISIS Adjacencies", isis_ok),
        ("MPLS LDP Sessions", ldp_ok),
        ("BGP Peering", bgp_ok),
        ("MPLS Forwarding", mpls_fwd_ok),
        ("GRE Backup Tunnel", gre_ok),
        ("End-to-End Connectivity", connectivity_ok)
    ]
    
    for check_name, result in checks:
        status = "success" if result else "warning" if check_name == "GRE Backup Tunnel" else "error"
        print_status(status, f"{check_name}: {'PASS' if result else 'FAIL'}")
    
    if path_type == "mpls":
        print_status("success", "Transport Mode: MPLS Label Switching (Optimal)")
    elif path_type == "ip":
        print_status("warning", "Transport Mode: IP Routing (Fallback)")
    
    if remediation_attempted:
        print_status("info", "Automated remediation was triggered during this run")
    
    print()
    
    # Exit code based on critical checks
    if bgp_ok and connectivity_ok:
        print_status("success", "Network validation PASSED")
        sys.exit(0)
    else:
        print_status("error", "Network validation FAILED")
        sys.exit(1)

if __name__ == "__main__":
    main()
