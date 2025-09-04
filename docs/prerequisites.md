# 🔧 Prerequisites

Before setting up APMS Studio Lite, ensure your system meets the following requirements.

## System Requirements

### Minimum Requirements
- **RAM**: 4GB minimum, 8GB recommended
- **Disk**: 5GB free space
- **OS**: Linux, macOS, or Windows with WSL2
- **Network**: Stable internet connection for initial setup

### Recommended Requirements
- **RAM**: 8GB or more
- **Disk**: 10GB+ free space
- **CPU**: Multi-core processor (4+ cores)
- **Network**: High-speed internet for data generation testing

## Software Dependencies

### Required Software

#### Docker & Docker Compose
```bash
# Check Docker installation
docker --version
docker compose version

# Minimum versions
# Docker: 20.10+
# Docker Compose: 2.0+
```

**Installation:**
- **Linux**: Follow [official Docker installation guide](https://docs.docker.com/engine/install/)
- **macOS**: Install [Docker Desktop for Mac](https://docs.docker.com/desktop/install/mac-install/)
- **Windows**: Install [Docker Desktop for Windows](https://docs.docker.com/desktop/install/windows-install/)

#### Python 3.11+ (for local development and data generators)
```bash
# Check Python version
python3 --version

# Should show: Python 3.11.x or higher
```

**Installation:**
- **Linux**: `sudo apt install python3.11 python3-pip`
- **macOS**: Install via [Homebrew](https://brew.sh/) or [python.org](https://www.python.org/)
- **Windows**: Download from [python.org](https://www.python.org/)

#### Git
```bash
# Check Git installation
git --version

# Minimum version: 2.0+
```

**Installation:**
- **Linux**: `sudo apt install git`
- **macOS**: `brew install git`
- **Windows**: Download from [git-scm.com](https://git-scm.com/)

### Optional Software

#### Web Browser
- **Chrome/Edge**: Recommended for best Grafana experience
- **Firefox/Safari**: Also supported

#### Code Editor
- **VS Code**: Recommended with Python and Docker extensions
- **PyCharm**: Good alternative for Python development
- **Any editor**: Vim, Emacs, etc.

## Network Configuration

### Port Requirements
Ensure these ports are available on your system:

| Port | Service | Purpose |
|------|---------|---------|
| 3300 | Grafana | Web dashboard |
| 18085 | EMQX | MQTT management interface |
| 1883 | EMQX | MQTT broker (if exposing to host) |
| 5432 | PostgreSQL | Database (internal) |
| 8000 | API | REST API (optional) |

### Firewall Configuration
```bash
# Linux: Check if ports are open
sudo ufw status

# Allow required ports (if using firewall)
sudo ufw allow 3300
sudo ufw allow 18085
sudo ufw allow 1883
```

### Docker Network
Ensure Docker can create networks and containers:
```bash
# Check Docker daemon
docker system info

# Test Docker networking
docker run --rm hello-world
```

## Hardware Considerations

### Memory (RAM)
- **4GB**: Basic functionality, may be slow with large datasets
- **8GB**: Good for development and testing
- **16GB+**: Optimal for performance testing and multiple services

### Storage
- **5GB**: Minimum for Docker images and data
- **10GB+**: Recommended for logs and test data
- **SSD**: Preferred for better Docker performance

### CPU
- **2 cores**: Minimum for basic operation
- **4+ cores**: Recommended for concurrent data generation
- **Modern CPU**: Better for container performance

## Environment Setup

### Linux/macOS
```bash
# Clone repository
git clone https://github.com/IkoAfianando/apms-studio-lite
cd apms-studio-lite

# Make scripts executable
chmod +x *.sh
chmod +x tools/*.py
```

### Windows (WSL2)
```bash
# Ensure WSL2 is installed and configured
wsl --list --verbose

# Use WSL2 terminal for all commands
# Docker Desktop should be configured to use WSL2
```

## Verification

### Test Docker Setup
```bash
# Test Docker installation
docker --version
docker compose version

# Test Docker functionality
docker run --rm hello-world

# Check available resources
docker system df
```

### Test Python Setup
```bash
# Test Python installation
python3 --version
pip3 --version

# Test required packages
pip3 install paho-mqtt python-dotenv psycopg2-binary
```

### Test Network Connectivity
```bash
# Test internet connectivity
curl -I https://registry-1.docker.io

# Test Git connectivity
git ls-remote https://github.com/IkoAfianando/apms-studio-lite.git
```

## Troubleshooting Prerequisites

### Docker Issues
```bash
# Check Docker service status
sudo systemctl status docker

# Restart Docker service
sudo systemctl restart docker

# Check Docker daemon logs
sudo journalctl -u docker -f
```

### Permission Issues
```bash
# Add user to docker group (Linux)
sudo usermod -aG docker $USER

# Logout and login again, or run:
newgrp docker
```

### Port Conflicts
```bash
# Check what's using specific ports
sudo lsof -i :3300
sudo lsof -i :1883

# Find available ports
sudo netstat -tulpn | grep :3300
```

## Next Steps

Once all prerequisites are met:
1. [Complete Setup Guide](setup-guide.md)
2. [Environment Configuration](environment-config.md)
3. [Data Generation](data-generation.md)

## Support

If you encounter issues with prerequisites:
- Check the [Troubleshooting](troubleshooting.md) guide
- Review Docker and system logs
- Ensure all minimum requirements are met
