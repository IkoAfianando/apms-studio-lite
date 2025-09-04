# 🚀 Quick Start

A comprehensive local development environment for simulating the APMS (Advanced Process Monitoring System) data flow: MQTT → EMQX → Ingestor → Postgres → Grafana.

## 5-Minute Setup

```bash
# 1. Clone and setup
git clone https://github.com/IkoAfianando/apms-studio-lite
cd apms-studio-lite

# 2. Configure environment
cp .env.example .env

# 3. Start all services
docker compose up --build -d

# 4. Wait for services to be ready (2-3 minutes)
docker compose ps

# 5. Generate sample data
./quick_data.sh 100

# 6. Open dashboard
open http://localhost:3300  # admin/admin
```

**That's it!** Your APMS dashboard will be running with real-time data.

## What You'll Get

- ✅ **Complete Data Pipeline**: MQTT → Database → Visualization
- ✅ **Real-time Monitoring**: Live dashboards with auto-refresh
- ✅ **Multi-site Support**: Simulate multiple plants and edge devices
- ✅ **Rich Data Types**: System metrics, production data, alerts, and more
- ✅ **Easy Setup**: Docker-based with one-command deployment
- ✅ **Extensible**: Add custom metrics and dashboards easily

## Architecture Overview

```
[MQTT Publisher] → [EMQX Broker] → [Ingestor Service] → [Postgres DB] → [Grafana Dashboard]
     ↑                    ↑                ↑                     ↑              ↑
   Test Data         Message Broker    Data Processing     Data Storage   Visualization
```

## Next Steps

- [Complete Setup Guide](setup-guide.md) - Detailed installation instructions
- [Data Generation](data-generation.md) - Generate test data
- [Services Overview](services-overview.md) - Understand each component
- [Troubleshooting](troubleshooting.md) - Common issues and solutions
