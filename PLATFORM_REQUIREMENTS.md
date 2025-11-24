# Platform Requirements & Compatibility

## Supported Platforms

### ✅ Linux (Recommended)
- **Ubuntu 20.04+**
- **Debian 11+**
- **RHEL/CentOS 8+**
- **Fedora 35+**

**Why Linux?**
- Native Docker support
- Native bash scripting
- Containerlab designed for Linux
- Best performance

### ✅ Windows with WSL2 (Supported)
- **Windows 10/11 with WSL2**
- **Ubuntu 20.04+ in WSL2**

**Setup Steps**:
```powershell
# Install WSL2
wsl --install

# Install Ubuntu
wsl --install -d Ubuntu-22.04

# Inside WSL2, install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Containerlab
bash -c "$(curl -sL https://get.containerlab.dev)"
```

**Important**: Run all commands inside WSL2, not Windows PowerShell.

### ❌ macOS (Not Supported)
**Issue**: Containerlab requires Linux kernel features not available on macOS.

**Workaround**: Use a Linux VM (VirtualBox, VMware, or cloud instance).

### ❌ Windows Native (Not Supported)
**Issue**: Bash scripts and Containerlab require Linux environment.

**Solution**: Use WSL2 (see above).

## System Requirements

### Minimum
- **CPU**: 2 cores
- **RAM**: 4 GB
- **Disk**: 10 GB free
- **Network**: Internet connection (for Docker image pulls)

### Recommended
- **CPU**: 4+ cores
- **RAM**: 8+ GB
- **Disk**: 20+ GB free
- **Network**: Fast internet (first run downloads ~500MB of images)

## Software Dependencies

### Required
- **Docker**: 20.10+
- **Containerlab**: 0.40+
- **Python**: 3.8+
- **Bash**: 4.0+

### Optional
- **Git**: For cloning repository
- **Text Editor**: For viewing configs

## Installation Guide

### Ubuntu/Debian
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Logout and login for group changes to take effect
# Or run: newgrp docker

# Install Containerlab
bash -c "$(curl -sL https://get.containerlab.dev)"

# Verify installations
docker --version
containerlab version
python3 --version
```

### RHEL/CentOS/Fedora
```bash
# Install Docker
sudo dnf install -y docker
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -aG docker $USER

# Install Containerlab
bash -c "$(curl -sL https://get.containerlab.dev)"

# Verify installations
docker --version
containerlab version
python3 --version
```

### Windows (WSL2)
```bash
# Inside WSL2 Ubuntu terminal:

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Start Docker service
sudo service docker start

# Install Containerlab
bash -c "$(curl -sL https://get.containerlab.dev)"

# Verify installations
docker --version
containerlab version
python3 --version
```

## Permissions

### Docker Permissions
You need either:
1. **Root access** (run with `sudo`)
2. **Docker group membership** (recommended)

```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Logout and login, or run:
newgrp docker

# Test (should work without sudo)
docker ps
```

### Containerlab Permissions
Containerlab requires root for network namespace operations:
```bash
# Always use sudo with containerlab
sudo containerlab deploy -t backbone.clab.yml
```

## Network Requirements

### Ports
No external ports need to be opened. All communication is internal to Docker.

### Internet Access
Required for:
- Pulling Docker images (first run only)
- Alpine package installation (`apk add`)

### Firewall
Docker manages its own iptables rules. No manual firewall configuration needed.

## Troubleshooting Platform Issues

### Issue: "docker: command not found"
**Solution**: Docker not installed or not in PATH
```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
```

### Issue: "permission denied while trying to connect to Docker"
**Solution**: User not in docker group
```bash
sudo usermod -aG docker $USER
newgrp docker
```

### Issue: "containerlab: command not found"
**Solution**: Containerlab not installed
```bash
bash -c "$(curl -sL https://get.containerlab.dev)"
```

### Issue: "Cannot connect to the Docker daemon"
**Solution**: Docker service not running
```bash
# Linux
sudo systemctl start docker

# WSL2
sudo service docker start
```

### Issue: Scripts won't execute (Permission denied)
**Solution**: Make scripts executable
```bash
chmod +x setup_gre.sh simulate_failure.sh network_validator.py
```

### Issue: "bash: ./setup_gre.sh: /bin/bash: bad interpreter"
**Solution**: Windows line endings (CRLF) instead of Unix (LF)
```bash
# Install dos2unix
sudo apt install dos2unix

# Convert files
dos2unix setup_gre.sh simulate_failure.sh
```

## Cloud Platform Support

### ✅ AWS EC2
- Use Ubuntu 22.04 AMI
- Instance type: t3.medium or larger
- Security group: No inbound rules needed (all internal)

### ✅ Google Cloud Compute Engine
- Use Ubuntu 22.04 image
- Machine type: e2-medium or larger
- Firewall: No rules needed

### ✅ Azure Virtual Machines
- Use Ubuntu 22.04 image
- Size: Standard_B2s or larger
- NSG: No inbound rules needed

### ✅ DigitalOcean Droplets
- Use Ubuntu 22.04 image
- Size: Basic 2GB or larger

## Testing Your Environment

Run this quick test to verify your environment is ready:

```bash
# Test Docker
docker run --rm hello-world

# Test Python
python3 -c "import subprocess, re, sys, time, json; print('Python OK')"

# Test Containerlab
sudo containerlab version

# Test bash
bash --version

# All tests passed? You're ready to deploy!
```

## Performance Notes

### First Run
- Downloads ~500MB of Docker images
- Takes 5-10 minutes depending on internet speed

### Subsequent Runs
- Uses cached images
- Deployment takes ~30 seconds
- Protocol convergence takes 30-60 seconds

### Resource Usage
- 5 containers running
- ~500MB RAM total
- Minimal CPU usage
- ~1GB disk space

## Known Limitations

### Containerlab Limitations
- Requires Linux kernel
- Needs root/sudo access
- Cannot run on macOS natively
- Cannot run on Windows natively (use WSL2)

### Docker Limitations
- Requires virtualization support in BIOS
- May conflict with other virtualization software (VirtualBox, VMware)
- Requires sufficient disk space for images

### Script Limitations
- Bash scripts require Unix environment
- Python 3.8+ required
- Assumes standard Docker networking

## Recommended Development Environment

For the best experience:
```
OS: Ubuntu 22.04 LTS
RAM: 8GB
CPU: 4 cores
Disk: 20GB free
Docker: Latest stable
Containerlab: Latest stable
Python: 3.10+
Terminal: Any modern terminal with color support
```

## Getting Help

If you encounter platform-specific issues:

1. **Check Docker**: `docker ps` should work
2. **Check Containerlab**: `sudo containerlab version` should work
3. **Check Python**: `python3 --version` should show 3.8+
4. **Check Permissions**: `groups` should include `docker`
5. **Check Logs**: `docker logs <container-name>`

For more help:
- Docker docs: https://docs.docker.com/
- Containerlab docs: https://containerlab.dev/
- FRRouting docs: https://docs.frrouting.org/
