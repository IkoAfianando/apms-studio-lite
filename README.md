# APMS Studio Lite - Local Simulator

A comprehensive local development environment for simulating the APMS (Advanced Process Monitoring System) data flow: MQTT → EMQX → Ingestor → Postgres → Grafana.

## 🚀 Quick Start (5 minutes)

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

## 📋 Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Complete Setup Guide](#complete-setup-guide)
- [Environment Configuration](#environment-configuration)
- [Data Generation](#data-generation)
- [Database Seeding](#database-seeding)
- [Services Overview](#services-overview)
- [Troubleshooting](#troubleshooting)
- [Development](#development)
- [API Reference](#api-reference)

## 📖 Overview

This simulator replicates the production APMS architecture on your local machine, allowing safe testing of the entire data pipeline before deploying to factory servers.

### Architecture

```
[MQTT Publisher] → [EMQX Broker] → [Ingestor Service] → [Postgres DB] → [Grafana Dashboard]
     ↑                    ↑                ↑                     ↑              ↑
   Test Data         Message Broker    Data Processing     Data Storage   Visualization
```

### Key Features

- ✅ **Complete Data Pipeline**: MQTT → Database → Visualization
- ✅ **Real-time Monitoring**: Live dashboards with auto-refresh
- ✅ **Multi-site Support**: Simulate multiple plants and edge devices
- ✅ **Rich Data Types**: System metrics, production data, alerts, and more
- ✅ **Easy Setup**: Docker-based with one-command deployment
- ✅ **Extensible**: Add custom metrics and dashboards easily

## 🔧 Prerequisites

- **Docker & Docker Compose** (latest versions recommended)
- **Python 3.11+** (for local development and data generators)
- **Git** (for cloning the repository)
- **Web Browser** (for accessing dashboards)

### System Requirements

- **RAM**: 4GB minimum, 8GB recommended
- **Disk**: 5GB free space
- **OS**: Linux, macOS, or Windows with WSL2

## 📚 Complete Setup Guide

### Step 1: Clone Repository

```bash
git clone <repository-url>
cd apms-studio-lite
```

### Step 2: Environment Configuration

#### Option A: Use Existing .env (Recommended)

The project comes with a pre-configured `.env` file:

```bash
# Check if .env exists
ls -la .env

# If it exists, you're ready to go!
# If not, copy from example:
cp .env.example .env
```

#### Option B: Manual Configuration

Copy the example file and customize:

```bash
cp .env.example .env
```

Edit `.env` with your preferred settings:

```bash
# Database Configuration
POSTGRES_PASSWORD=your_secure_password
POSTGRES_USER=apms
POSTGRES_DB=apms

# MQTT Configuration
MQTT_HOST=emqx          # Use 'localhost' if running generators from host
MQTT_PORT=1883
MQTT_TOPIC=apms/v1/+/+/+

# Database Connections
PG_DSN=dbname=apms user=apms password=your_secure_password host=postgres
DATABASE_URL=postgresql://apms:your_secure_password@postgres:5432/apms
```

#### Environment Files Reference

| File | Purpose | When to Use |
|------|---------|-------------|
| `.env` | Production/local settings | Always use this for running services |
| `.env.example` | Template with defaults | Copy to create your `.env` |

### Step 3: Start Services

```bash
# Start all services in background
docker compose up --build -d

# Wait for services to be healthy (2-3 minutes)
# Monitor progress:
docker compose logs -f --tail=10
```

### Step 4: Verify Services

```bash
# Check all services are running
docker compose ps

# Expected output:
NAME                    STATUS
ls_emqx                 running (healthy)
ls_postgres            running (healthy)
ls_ingestor            running (healthy)
ls_grafana             running (healthy)
ls_api                 running (healthy)
```

### Step 5: Access Interfaces

| Service | URL | Credentials | Purpose |
|---------|-----|-------------|---------|
| **Grafana** | http://localhost:3300 | admin/admin | Main dashboard |
| **EMQX** | http://localhost:18085 | admin/public | MQTT monitoring |
| **API** | http://localhost:8000 | - | REST API (if needed) |

### Step 6: Generate Sample Data

Choose one of these options:

#### Option A: Quick Data Generation (Recommended)

```bash
# Generate 100 sample records quickly
./quick_data.sh 100
```

#### Option B: Enhanced Data Generator

```bash
# Run the comprehensive data generator
python tools/enhanced_data_generator.py
```

#### Option C: Manual Data Generation

```bash
# From host (requires MQTT port exposure)
MQTT_HOST=localhost python tools/data_generator.py

# Or from container (always works)
docker cp tools/data_generator.py ls_ingestor:/tmp/
docker exec -it ls_ingestor bash -c "cd /tmp && python data_generator.py"
```

### Step 7: View Dashboard

1. **Open Grafana**: http://localhost:3300
2. **Login**: admin / admin
3. **Navigate**: Dashboards → "APMS Studio Lite - Manufacturing Analytics Dashboard"
4. **Enjoy**: Real-time data visualization!

## ⚙️ Environment Configuration

### .env File Structure

```bash
# Database Configuration
POSTGRES_PASSWORD=pgpass          # Database password
POSTGRES_USER=apms               # Database username
POSTGRES_DB=apms                 # Database name

# MQTT Configuration
MQTT_HOST=emqx                   # MQTT broker hostname
MQTT_PORT=1883                   # MQTT broker port
MQTT_TOPIC=apms/v1/+/+/+         # MQTT topic pattern

# Database Connections
PG_DSN=dbname=apms user=apms password=pgpass host=postgres
DATABASE_URL=postgresql://apms:pgpass@postgres:5432/apms
```

### Configuration Options

#### For Local Development

```bash
# Use localhost for MQTT when running generators from host
MQTT_HOST=localhost
MQTT_PORT=1883

# Use local database
DATABASE_URL=postgresql://apms:pgpass@localhost:5432/apms
```

#### For Docker Environment

```bash
# Use service names for inter-container communication
MQTT_HOST=emqx
DATABASE_URL=postgresql://apms:pgpass@postgres:5432/apms
```

## 📊 Data Generation

### Available Data Generators

| Generator | Purpose | Data Types | Best For |
|-----------|---------|------------|----------|
| `enhanced_data_generator.py` | Complete simulation | System + Production + AI | Full testing |
| `data_generator.py` | Full metrics | System + Machine + Quality | Dashboard testing |
| `custom_data_generator.py` | Machine only | Production metrics | Basic testing |
| `publisher.py` | Manual publishing | Any custom data | Development |

### Running Data Generators

#### Method 1: From Host (Recommended)

```bash
# 1. Ensure MQTT port is exposed in docker-compose.yml
# Add this under emqx service ports:
# - "1883:1883"

# 2. Update .env
echo "MQTT_HOST=localhost" >> .env

# 3. Run generator
cd tools
python enhanced_data_generator.py
```

#### Method 2: From Container

```bash
# Copy and run inside ingestor container
docker cp tools/enhanced_data_generator.py ls_ingestor:/tmp/
docker exec -it ls_ingestor bash -c "cd /tmp && python enhanced_data_generator.py"
```

#### Method 3: Quick Scripts

```bash
# Generate specific number of records
./quick_data.sh 50

# Monitor data generation
./monitor.sh

# Performance testing
./performance_test.sh

# Load testing
./load_test.sh
```

### Data Generator Features

#### Enhanced Data Generator (`tools/enhanced_data_generator.py`)

**Generates:**
- ✅ System metrics (CPU, memory, disk I/O)
- ✅ Production rates and efficiency
- ✅ AI inference reports
- ✅ Camera status updates
- ✅ Machine logs
- ✅ System alerts
- ✅ Production downtime events

**Usage:**
```bash
# Run with custom MQTT host
MQTT_HOST=localhost python tools/enhanced_data_generator.py

# Run for specific duration
timeout 300 python tools/enhanced_data_generator.py
```

#### Standard Data Generator (`tools/data_generator.py`)

**Generates:**
- ✅ Machine metrics (cycle time, temperature, vibration)
- ✅ System metrics (CPU, memory, disk)
- ✅ Quality metrics (defect rates, accuracy)

**Usage:**
```bash
cd tools
python data_generator.py
```

### Custom Data Publishing

```bash
# Using publisher tool
cd tools
python publisher.py

# Manual MQTT message
docker run --rm --network apms-studio-lite_default \
  efrecon/mqtt-client pub -h emqx -t apms/v1/plantA/edge01/system \
  -m '{"ts":"2025-09-03T10:00:00Z","site_id":"plantA","edge_id":"edge01","source":"system","metrics":[{"name":"cpu_usage_pct","value":65.5,"unit":"%"}]}'
```

## 🌱 Database Seeding

### Available Seeders

#### 1. Sample Data Seeder (`scripts/seed_sample_data.py`)

**Purpose**: Populate database with initial manufacturing events and incidents.

```bash
# Run seeder
cd scripts
python seed_sample_data.py
```

**What it creates:**
- Production sites
- Machines
- Manufacturing events
- Incidents
- Basic relationships

#### 2. Tools Seeder (`tools/seeder.py`)

**Purpose**: Generate test data for development and testing.

```bash
cd tools
python seeder.py
```

#### 3. Docker Seeder Service

The `seeder` service in docker-compose.yml can be used for automated seeding:

```bash
# Run seeder profile
docker compose --profile seeder up

# Or run manually
docker compose run --rm seeder
```

### Seeding Workflow

```bash
# 1. Start services
docker compose up -d postgres

# 2. Wait for database to be ready
sleep 10

# 3. Run seeder
cd scripts
python seed_sample_data.py

# 4. Verify data
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT COUNT(*) FROM machine;"
```

### Seeding Options

#### For Development

```bash
# Quick seeding with minimal data
cd scripts
python seed_sample_data.py --minimal

# Full seeding with comprehensive data
cd scripts
python seed_sample_data.py --full
```

#### For Testing

```bash
# Generate test scenarios
cd tools
python seeder.py --scenarios

# Generate edge cases
cd tools
python seeder.py --edge-cases
```

## 🏗️ Services Overview

### EMQX (MQTT Broker)

**Purpose**: Message broker for IoT data ingestion

```bash
# Access dashboard
open http://localhost:18085
# Credentials: admin/public

# Check MQTT status
docker compose exec emqx emqx_ctl status

# View MQTT clients
docker compose exec emqx emqx_ctl clients list
```

### Postgres (Database)

**Purpose**: Primary data storage with time-series optimization

```bash
# Access database
docker exec -it ls_postgres psql -U apms -d apms

# Check data counts
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT 'metrics_raw' as table_name, COUNT(*) as count FROM metrics_raw
UNION ALL
SELECT 'production_rates', COUNT(*) FROM production_rates
UNION ALL
SELECT 'system_alerts', COUNT(*) FROM system_alerts;"

# View recent data
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT * FROM metrics_raw ORDER BY ts DESC LIMIT 5;"
```

### Ingestor (Data Processor)

**Purpose**: MQTT message processing and database insertion

```bash
# View ingestor logs
docker compose logs -f ingestor

# Check ingestor health
docker compose exec ingestor python -c "import psycopg2; psycopg2.connect('dbname=apms user=apms password=pgpass host=postgres'); print('DB Connected')"

# Restart ingestor
docker compose restart ingestor
```

### Grafana (Visualization)

**Purpose**: Real-time dashboards and analytics

```bash
# Access dashboard
open http://localhost:3300
# Credentials: admin/admin

# Check Grafana health
docker compose exec grafana curl -f http://localhost:3000/api/health

# Reload dashboards
curl -X POST "http://admin:admin@localhost:3300/api/admin/provisioning/dashboards/reload"
```

### API (FastAPI Backend)

**Purpose**: REST API for additional functionality

```bash
# Access API documentation
open http://localhost:8000/docs

# Check API health
curl http://localhost:8000/health

# View API logs
docker compose logs -f api
```

## 🔍 Troubleshooting

### Common Issues

#### "No data" in Grafana Dashboard

**Symptoms**: Dashboard panels show "No data"

**Solutions**:

```bash
# 1. Check if data exists
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT COUNT(*) FROM metrics_raw;"

# 2. Generate sample data
./quick_data.sh 50

# 3. Check data generator logs
docker compose logs ingestor --tail=20

# 4. Verify MQTT connection
docker exec -it ls_ingestor python -c "import paho.mqtt.client as mqtt; client = mqtt.Client(); client.connect('emqx', 1883, 60); print('Connected')"
```

#### Services Won't Start

**Symptoms**: `docker compose ps` shows unhealthy services

**Solutions**:

```bash
# 1. Check service logs
docker compose logs <service_name>

# 2. Restart specific service
docker compose restart <service_name>

# 3. Clean restart
docker compose down -v
docker compose up --build -d

# 4. Check resource usage
docker system df
```

#### MQTT Connection Refused

**Symptoms**: Data generators fail with connection errors

**Solutions**:

```bash
# 1. Expose MQTT port
# Edit docker-compose.yml, add under emqx ports:
# - "1883:1883"

# 2. Restart EMQX
docker compose restart emqx

# 3. Update environment
echo "MQTT_HOST=localhost" > .env

# 4. Test connection
docker run --rm --network apms-studio-lite_default efrecon/mqtt-client pub -h emqx -t test -m "test"
```

#### Database Connection Issues

**Symptoms**: Services can't connect to Postgres

**Solutions**:

```bash
# 1. Check database status
docker compose exec postgres pg_isready -U apms -d apms

# 2. View database logs
docker compose logs postgres

# 3. Reset database
docker compose down -v
docker compose up --build -d postgres

# 4. Wait for database to be ready
sleep 30
```

### Performance Issues

```bash
# Monitor resource usage
docker stats

# Check disk space
df -h

# View service logs for errors
docker compose logs --tail=100

# Restart all services
docker compose restart
```

### Data Verification

```bash
# Check all data tables
docker exec -it ls_postgres psql -U apms -d apms -c "
\dt
"

# Count records in each table
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT schemaname, tablename, n_tup_ins as inserts
FROM pg_stat_user_tables
ORDER BY n_tup_ins DESC;
"

# View recent metrics
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT ts, site_id, edge_id, name, val_num, unit
FROM metrics_raw
ORDER BY ts DESC
LIMIT 10;
"
```

## 💻 Development

### Local Development Setup

```bash
# 1. Setup Python environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Setup environment
cp .env.example .env
# Edit .env with local settings

# 4. Run tests
pytest tests/

# 5. Start local services
docker compose up -d postgres emqx

# 6. Run ingestor locally
cd ingestor
python app.py
```

### Testing

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_app.py::test_specific_function

# Run with coverage
pytest --cov=app tests/

# Run integration tests
pytest tests/ --tag=integration
```

### Code Quality

```bash
# Format code
black .

# Lint code
flake8 .

# Type checking
mypy .

# Security check
bandit -r .
```

### Contributing

1. **Fork** the repository
2. **Create** a feature branch
3. **Make** your changes
4. **Test** thoroughly
5. **Submit** a pull request

## 📚 API Reference

### REST API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Service health check |
| `/metrics` | GET | System metrics |
| `/sites` | GET | List production sites |
| `/machines` | GET | List machines |
| `/events` | GET | Manufacturing events |

### MQTT Topics

| Topic Pattern | Description | Payload Format |
|---------------|-------------|----------------|
| `apms/v1/{site}/{edge}/system` | System metrics | SystemMetrics |
| `apms/v1/{site}/{edge}/production` | Production data | ProductionRate |
| `apms/v1/{site}/{edge}/inference` | AI results | InferenceReport |
| `apms/v1/{site}/{edge}/camera` | Camera status | CameraStatus |
| `apms/v1/{site}/{edge}/alerts` | System alerts | SystemAlert |

### Database Schema

#### Core Tables

- `metrics_raw` - Time-series metrics data
- `production_rates` - Manufacturing production data
- `system_alerts` - System alerts and notifications
- `machine_logs` - Machine operation logs
- `inference_reports` - AI model inference results
- `camera_status` - Camera monitoring data
- `downtime_events` - Production downtime tracking

## 📞 Support

### Getting Help

1. **Check this README** - Most common issues are covered here
2. **Review logs** - `docker compose logs` often shows the problem
3. **Check GitHub Issues** - Search for similar problems
4. **Create an Issue** - If you can't find a solution

### Useful Commands

```bash
# View all logs
docker compose logs -f

# View specific service logs
docker compose logs -f <service_name>

# Restart everything
docker compose down
docker compose up --build -d

# Clean restart (removes all data)
docker compose down -v
docker compose up --build -d

# Update services
docker compose pull
docker compose up --build -d
```

---

**Happy simulating! 🎉**

For more advanced usage and customization, see the [ENHANCED_SOP.md](ENHANCED_SOP.md) file.

## Complete Setup & Visualization Guide

### Step 1: Initial Setup
```bash
# Clone the repository
git clone <repository-url>
cd apms-studio-lite

# Start all services (this may take 2-3 minutes)
docker compose up --build -d

# Wait for services to be healthy
docker compose ps
```

### Step 2: Verify All Services Are Running
```bash
# Check service status
docker compose ps

# Expected output should show all services as "running" or "healthy"
NAME                    STATUS
ls_emqx                 running
ls_postgres             healthy
ls_ingestor             running
ls_grafana              running
```

### Step 3: Access Service Interfaces
```bash
# EMQX MQTT Broker Dashboard
open http://localhost:18085
# Username: admin, Password: public

# Grafana Analytics Dashboard
open http://localhost:3300
# Username: admin, Password: admin
```

### Step 4: View the Pre-configured Dashboard
1. **Open Grafana:** http://localhost:3300
2. **Login:** admin / admin
3. **Navigate to Dashboard:**
   - Click on the menu (☰) → Dashboards
   - Select "APMS Studio Lite - Manufacturing Analytics Dashboard"
4. **Explore the Dashboard:**
   - All 9 panels should be visible
   - Some panels may show "No data" initially (this is normal)
   - The dashboard auto-refreshes every 30 seconds

### Step 5: Generate Test Data
```bash
# Option 1: Use the advanced data generator (recommended)
docker run --rm --network apms-studio-lite_default \
  -v $(pwd)/tools:/tools \
  -e MQTT_HOST=emqx \
  python:3.11-slim \
  bash -c "pip install paho-mqtt python-dotenv && cd /tools && timeout 30 python data_generator.py"

# Option 2: Send a single test message
docker run --rm --network apms-studio-lite_default \
  efrecon/mqtt-client pub -h emqx -t apms/v1/plantA/edge01/machine \
  -m '{"ts":"2025-09-02T15:00:00Z","site_id":"plantA","edge_id":"edge01","source":"machine","metrics":[{"name":"cycle_time_s","value":120.5,"unit":"s"}]}'
```

### Step 6: Verify Data Flow
```bash
# Check ingestor logs for successful processing
docker compose logs --no-log-prefix ingestor --tail=5

# Query database for stored metrics
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT COUNT(*) as total_metrics FROM metrics_raw;"

# Expected output: total_metrics should be > 0
```

### Step 7: Explore Dashboard Features
Once data is flowing, explore these dashboard panels:

1. **Cycle Time Trends** - Watch manufacturing cycle times over time
2. **System Metrics Overview** - See recent data in table format
3. **CPU Usage by Edge Device** - Compare CPU usage across devices
4. **Memory Usage Trends** - Monitor memory usage over time
5. **Disk I/O Performance** - Track disk read/write performance
6. **Metrics Summary** - View total metrics count
7. **Active Edge Devices** - See number of active devices
8. **Data Ingestion Rate** - Monitor data ingestion speed
9. **Recent Alerts & Status** - Check for any alerts or status messages

### Step 8: Advanced Usage
```bash
# Run continuous data generation
docker run --rm --network apms-studio-lite_default \
  -v $(pwd)/tools:/tools \
  -e MQTT_HOST=emqx \
  python:3.11-slim \
  bash -c "pip install paho-mqtt python-dotenv && cd /tools && python data_generator.py"

# Monitor all services
docker compose logs -f

# Stop all services
docker compose down

# Clean restart (removes all data)
docker compose down -v
docker compose up --build -d
```

## Services

### EMQX (MQTT Broker)
- **Purpose:** Message broker for edge data ingress
- **Access:** http://localhost:18085
- **Config:** Standard EMQX 5.8 with MQTT over port 1883
- **Port Mapping:** 1883:1883 (for host access), 18085:18083 (dashboard only)
- **Note:** MQTT port must be exposed to run data generators from host machine

### Postgres (Database)
- **Purpose:** Structured event storage with schema constraints
- **Credentials:** User: `apms`, Password: `pgpass`, DB: `apms`
- **Schema:** `metrics_raw` table with UNIQUE constraints for deduplication

### Ingestor (Data Processor)
- **Purpose:** Translates MQTT events into database writes
- **Features:**
  - Payload validation with Pydantic
  - Error handling and reconnection logic
  - Graceful shutdown
  - Structured logging

### Grafana (Visualization)
- **Purpose:** Client-facing dashboards for KPIs and monitoring
- **Access:** http://localhost:3300
- **Auto-Setup:** Pre-configured PostgreSQL datasource and APMS dashboard
- **Features:**
  - Real-time metrics visualization
  - Manufacturing KPIs (cycle time, efficiency, quality)
  - System monitoring (CPU, memory, disk I/O)
  - Multi-site and multi-edge device support
  - Interactive time range selection
  - Auto-refresh every 30 seconds

## Development

### Running Tests
```bash
cd ingestor
pip install -r requirements.txt
pytest ../tests/
```

### Local Publisher Tool
```bash
cd tools
python publisher.py
```

### Environment Variables
Configure via `.env` file:
- `MQTT_HOST`, `MQTT_PORT`, `MQTT_TOPIC`
- `PG_DSN` for database connection
- Postgres credentials

## Data Flow Testing

1. **Publish Sample Data:** Use the Docker command above or `tools/publisher.py`
2. **Monitor EMQX:** Check dashboard for message throughput
3. **Check Ingestor Logs:** `docker compose logs --no-log-prefix ingestor -f`
4. **Query Database:** Verify data persistence and constraints
5. **Visualize in Grafana:** View the pre-configured dashboard with real-time data

## Advanced Features

### Automated Data Generation
The project includes two data generators for different use cases:

#### Full Data Generator (`tools/data_generator.py`)
**Recommended for complete testing:**
```bash
cd tools
python data_generator.py
```

**Features:**
- **Multi-Site Simulation:** Generates data for plantA, plantB, plantC
- **Multi-Edge Devices:** Simulates edge01, edge02, edge03, edge04
- **Complete Metrics Coverage:**
  - Machine metrics (cycle time, temperature, vibration, power, efficiency)
  - System metrics (CPU usage, memory, disk I/O, network latency)
  - Quality metrics (defect rates, inspection results, measurement accuracy)
- **Realistic Values:** Industry-standard ranges and distributions
- **Continuous Generation:** Runs indefinitely with 10-second intervals

#### Custom Data Generator (`tools/custom_data_generator.py`)
**For machine-focused testing:**
```bash
cd tools
python custom_data_generator.py
```

**Features:**
- Machine metrics only (cycle_time_s, temperature_c, vibration_mm_s, etc.)
- Simpler, more focused data generation
- Good for testing basic data flow without system metrics

**Note:** Use `data_generator.py` for complete dashboard testing, as Grafana panels require system metrics (CPU, memory, disk) that are only generated by the full data generator.

### Pre-configured Dashboard Panels

The Grafana dashboard includes:

1. **Cycle Time Trends** - Time series of manufacturing cycle times
2. **System Metrics Overview** - Recent data table
3. **CPU Usage by Edge Device** - Bar chart comparison
4. **Memory Usage Trends** - Multi-series time chart
5. **Disk I/O Performance** - Read/write performance visualization
6. **Metrics Summary** - Total metrics count with thresholds
7. **Active Edge Devices** - Current device count
8. **Data Ingestion Rate** - Messages per minute
9. **Recent Alerts & Status** - Quality and status information

## Monitoring & Troubleshooting

### Service Health Checks
```bash
# Check all service statuses
docker compose ps

# Check specific service health
docker compose exec postgres pg_isready -U apms -d apms
docker compose exec grafana curl -f http://localhost:3000/api/health

# View service logs
docker compose logs ingestor
docker compose logs postgres
docker compose logs grafana
```

### Common Issues & Solutions

#### Issue: "No data" in Grafana Dashboard
**Common Causes:**
- Using `custom_data_generator.py` instead of `data_generator.py` (custom only generates machine metrics)
- MQTT port not exposed to host (connection refused when running from host)
- Services not fully started yet

**Solutions:**
```bash
# Solution 1: Use the full data generator (includes system metrics)
docker cp tools/data_generator.py ls_ingestor:/tmp/
docker exec -it ls_ingestor bash -c "cd /tmp && MQTT_HOST=emqx python data_generator.py"

# Solution 2: Expose MQTT port and run from host
# Edit docker-compose.yml to add: - "1883:1883" under emqx ports
docker compose restart emqx
cd tools && MQTT_HOST=localhost python data_generator.py

# Solution 3: Send test message directly
docker run --rm --network apms-studio-lite_default \
  efrecon/mqtt-client pub -h emqx -t apms/v1/plantA/edge01/system \
  -m '{"ts":"2025-09-02T15:00:00Z","site_id":"plantA","edge_id":"edge01","source":"system","metrics":[{"name":"cpu_usage_pct","value":45.2,"unit":"%"}]}'

# Verify data was ingested
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT name, COUNT(*) FROM metrics_raw GROUP BY name ORDER BY name;"
```

#### Issue: Grafana Shows Authentication Errors
**Solution:**
```bash
# Reset Grafana data
docker compose down -v
docker compose up --build -d

# Wait 30 seconds for services to initialize
sleep 30

# Access Grafana
open http://localhost:3300
```

#### Issue: Port Conflicts
**Solution:**
```bash
# Check what's using the ports
lsof -i :3300
lsof -i :18085

# Stop conflicting services or change ports in docker-compose.yml
```

#### Issue: MQTT Connection Refused
**Symptoms:** `ConnectionRefusedError: [Errno 111] Connection refused`
**Causes:**
- MQTT port not exposed to host
- Running data generator from host without proper configuration
- EMQX service not fully started

**Solutions:**
```bash
# Solution 1: Expose MQTT port in docker-compose.yml
# Add this under emqx ports section:
# - "1883:1883"

# Then restart EMQX
docker compose restart emqx

# Update .env file
echo "MQTT_HOST=localhost" > .env

# Run data generator from host
cd tools && python data_generator.py

# Solution 2: Run data generator inside container (recommended)
docker cp tools/data_generator.py ls_ingestor:/tmp/
docker exec -it ls_ingestor bash -c "cd /tmp && MQTT_HOST=emqx python data_generator.py"

# Verify MQTT connection
docker exec -it ls_ingestor python -c "import paho.mqtt.client as mqtt; client = mqtt.Client(); client.connect('emqx', 1883, 60); print('MQTT Connected')"
```

### Performance Monitoring
```bash
# Monitor data ingestion rate
docker compose logs --no-log-prefix ingestor -f | grep "Inserted"

# Check database size
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT pg_size_pretty(pg_database_size('apms'));"

# Monitor system resources
docker stats
```

### Data Validation
```bash
# Check data quality and completeness
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT
  COUNT(*) as total_metrics,
  COUNT(DISTINCT site_id) as sites,
  COUNT(DISTINCT edge_id) as edges,
  MIN(ts) as earliest_data,
  MAX(ts) as latest_data
FROM metrics_raw;"

# Verify all required metrics for dashboard are present
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT name, COUNT(*) as count
FROM metrics_raw
WHERE name IN ('cpu_usage_pct', 'memory_free_gb', 'disk_read_mb_s', 'disk_write_mb_s', 'cycle_time_s')
GROUP BY name
ORDER BY name;"

# Check for data gaps (missing system metrics)
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT
  CASE
    WHEN name LIKE 'cpu_%' THEN 'CPU Metrics'
    WHEN name LIKE 'memory_%' THEN 'Memory Metrics'
    WHEN name LIKE 'disk_%' THEN 'Disk Metrics'
    ELSE 'Other Metrics'
  END as metric_type,
  COUNT(*) as count
FROM metrics_raw
GROUP BY
  CASE
    WHEN name LIKE 'cpu_%' THEN 'CPU Metrics'
    WHEN name LIKE 'memory_%' THEN 'Memory Metrics'
    WHEN name LIKE 'disk_%' THEN 'Disk Metrics'
    ELSE 'Other Metrics'
  END
ORDER BY count DESC;"

# Verify data types and ranges
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT
  name,
  COUNT(*) as count,
  ROUND(AVG(val_num), 2) as avg_value,
  ROUND(MIN(val_num), 2) as min_value,
  ROUND(MAX(val_num), 2) as max_value
FROM metrics_raw
WHERE val_num IS NOT NULL
GROUP BY name
ORDER BY count DESC
LIMIT 15;"
```

## Recent Updates & Improvements

### v1.1.0 - Enhanced Data Generation & Troubleshooting
- **Added MQTT Port Exposure:** EMQX now exposes port 1883 for host access
- **Improved Data Generators:** Clear distinction between full and custom generators
- **Enhanced Troubleshooting:** Added specific solutions for common "No data" issues
- **Better Documentation:** Updated README with multiple data generation methods
- **Container-Based Generation:** Added instructions for running generators in containers
- **Data Validation Queries:** Added comprehensive database validation commands

### v1.0.0 - Initial Release
- **Security:** Environment-based credentials, no hardcoding
- **Reliability:** Reconnection logic, graceful shutdown, health checks
- **Validation:** Pydantic models for payload validation
- **Testing:** Unit tests with pytest
- **Monitoring:** Structured logging with levels
- **Database:** UNIQUE constraints for data integrity

## Quick Reference

### Essential Commands
```bash
# Start all services
docker compose up --build -d

# Check service status
docker compose ps

# Access services
# Grafana: http://localhost:3300 (admin/admin)
# EMQX: http://localhost:18085 (admin/public)

# Generate complete test data (inside container)
docker cp tools/data_generator.py ls_ingestor:/tmp/
docker exec -it ls_ingestor bash -c "cd /tmp && MQTT_HOST=emqx python data_generator.py"

# Check data in database
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT name, COUNT(*) FROM metrics_raw GROUP BY name ORDER BY name;"

# View logs
docker compose logs -f ingestor
docker compose logs -f postgres

# Stop all services
docker compose down
```

### Dashboard Panels & Required Metrics
- **CPU Usage by Edge Device** → `cpu_usage_pct`
- **Memory Usage Trends** → `memory_free_gb`
- **Disk I/O Performance** → `disk_read_mb_s`, `disk_write_mb_s`
- **Cycle Time Trends** → `cycle_time_s`
- **Recent Alerts & Status** → Text-based metrics with `val_text`

### Troubleshooting Checklist
1. ✅ Services running: `docker compose ps`
2. ✅ Data in database: Check metrics_raw table
3. ✅ Required metrics present: CPU, memory, disk metrics
4. ✅ Grafana datasource configured: PostgreSQL connection
5. ✅ Dashboard panels configured: Check query syntax
    "metrics": [
      {"name": "custom_metric", "value": 42.5, "unit": "units"},
      {"name": "another_metric", "value": "status_ok", "unit": "category"}
    ]
  }'
```

### Modifying Dashboard Panels
1. **Access Grafana:** http://localhost:3300
2. **Edit Dashboard:**
   - Click the dashboard title
   - Select "Edit"
   - Modify queries or add new panels
3. **Save Changes:**
   - Click "Save dashboard"
   - Changes persist in the container

### Extending Data Generator
```python
# Modify tools/data_generator.py to add new metrics
def generate_custom_metrics(edge_id, timestamp):
    return [
        {"name": "new_metric_name", "value": random.uniform(0, 100), "unit": "units"},
        {"name": "another_metric", "value": random.choice(["good", "bad", "warning"]), "unit": "status"}
    ]
```

### Adding New Sites/Devices
```bash
# Add new site and edge combinations
docker run --rm --network apms-studio-lite_default \
  efrecon/mqtt-client pub -h emqx -t apms/v1/plantD/edge05/machine \
  -m '{"ts":"2025-09-02T15:00:00Z","site_id":"plantD","edge_id":"edge05","source":"machine","metrics":[{"name":"cycle_time_s","value":150.0,"unit":"s"}]}'
```

## What You Can Achieve

### 🎯 **Complete IoT Data Pipeline**
- **MQTT Message Ingestion:** Real-time data collection from edge devices
- **Data Processing:** Automatic validation and transformation
- **Database Storage:** Structured data persistence with constraints
- **Visualization:** Professional dashboards with real-time updates

### 📊 **Manufacturing Analytics**
- **Production Monitoring:** Track cycle times, efficiency, and quality
- **Equipment Health:** Monitor CPU, memory, and system performance
- **Quality Control:** Defect rates and inspection results
- **Multi-Site Support:** Centralized view across multiple facilities

### 🚀 **Development & Testing**
- **Safe Environment:** Test without affecting production systems
- **Rapid Iteration:** Quick deployment and modification
- **Scalability Testing:** Simulate multiple devices and high data volumes
- **Integration Testing:** Validate complete system workflows

## Best Practices

### Data Management
- **Regular Cleanup:** Monitor database size and clean old data as needed
- **Backup Important Data:** Export critical metrics before resetting
- **Monitor Performance:** Watch for high ingestion rates that may impact performance

### Security
- **Change Default Passwords:** Update Grafana admin credentials for production use
- **Network Security:** Use proper firewall rules in production environments
- **Access Control:** Implement proper user roles and permissions

### Performance
- **Resource Monitoring:** Use `docker stats` to monitor container resource usage
- **Database Optimization:** Consider adding indexes for frequently queried fields
- **Batch Processing:** For high-volume data, consider batch inserts

## Performance Testing & Data Generation

### Quick Data Generation Methods

#### Method 1: Ready-to-Use Scripts (Easiest)
```bash
# Generate 50 messages quickly
./quick_data.sh 50

# Monitor data in real-time dashboard
./monitor.sh

# Run performance test (1000 messages)
./performance_test.sh

# Start load test (5 concurrent publishers)
./load_test.sh

# Generate realistic manufacturing data with patterns
docker cp tools/data_generator.py ls_ingestor:/tmp/

docker exec -it ls_ingestor bash -c "cd /tmp && MQTT_HOST=emqx python data_generator.py"
```

#### Method 2: Advanced Data Generator (Recommended)
```bash
# Generate data for 60 seconds with high volume
docker run --rm --network apms-studio-lite_default \
  -v $(pwd)/tools:/tools \
  -e MQTT_HOST=emqx \
  python:3.11-slim \
  bash -c "pip install paho-mqtt python-dotenv && cd /tools && timeout 60 python data_generator.py"

# Check data volume
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT COUNT(*) as total_metrics FROM metrics_raw;"
```

#### Method 2: Batch MQTT Messages
```bash
# Send multiple messages in a loop
for i in {1..50}; do
  docker run --rm --network apms-studio-lite_default \
    efrecon/mqtt-client pub -h emqx -t apms/v1/plantA/edge01/machine \
    -m "{\"ts\":\"2025-09-02T15:$(printf %02d $i):00Z\",\"site_id\":\"plantA\",\"edge_id\":\"edge01\",\"source\":\"machine\",\"metrics\":[{\"name\":\"cycle_time_s\",\"value\":$((RANDOM % 200 + 50)),\"unit\":\"s\"}]}"
  sleep 0.1
done
```

#### Method 3: High-Volume Performance Test
```bash
# Create a performance test script
cat > performance_test.sh << 'EOF'
#!/bin/bash

echo "🚀 Starting APMS Performance Test..."

# Configuration
MESSAGES=1000
CONCURRENT=10
SITES=("plantA" "plantB" "plantC")
EDGES=("edge01" "edge02" "edge03" "edge04")

echo "📊 Sending $MESSAGES messages with $CONCURRENT concurrent publishers..."

# Function to send messages
send_message() {
    local site=$1
    local edge=$2
    local msg_id=$3
    
    docker run --rm --network apms-studio-lite_default \
      efrecon/mqtt-client pub -h emqx -t apms/v1/$site/$edge/machine \
      -m "{\"ts\":\"2025-09-02T$(date +%H:%M:%S)Z\",\"site_id\":\"$site\",\"edge_id\":\"$edge\",\"source\":\"machine\",\"metrics\":[{\"name\":\"cycle_time_s\",\"value\":$((RANDOM % 150 + 75)),\"unit\":\"s\"},{\"name\":\"temperature_c\",\"value\":$((RANDOM % 40 + 20)),\"unit\":\"°C\"},{\"name\":\"efficiency_pct\",\"value\":$((RANDOM % 20 + 80)),\"unit\":\"%\"}]}"
}

# Send messages concurrently
for ((i=1; i<=MESSAGES; i++)); do
    site=${SITES[$RANDOM % ${#SITES[@]}]}
    edge=${EDGES[$RANDOM % ${#EDGES[@]}]}
    
    send_message $site $edge $i &
    
    # Control concurrency
    if (( i % CONCURRENT == 0 )); then
        wait
        echo "📤 Sent batch $((i/CONCURRENT)) ($i/$MESSAGES messages)"
    fi
done

wait
echo "✅ Performance test completed!"
EOF

chmod +x performance_test.sh
./performance_test.sh
```

### Advanced Data Generation Techniques

#### Method 4: Custom Data Generator with Realistic Patterns
```python
# Create custom_data_generator.py
cat > tools/custom_data_generator.py << 'EOF'
import json
import time
import random
import os
from datetime import datetime, timezone
import paho.mqtt.client as mqtt
from dotenv import load_dotenv

load_dotenv()

MQTT_HOST = os.getenv("MQTT_HOST", "emqx")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))

def generate_realistic_machine_data(edge_id, timestamp):
    """Generate realistic manufacturing data with patterns"""
    base_temp = 25 + random.uniform(-5, 15)  # Base temperature with variation
    efficiency = 85 + random.uniform(-10, 10)  # Efficiency with normal variation
    
    # Simulate machine wear over time (gradually increasing temperature)
    hours = int(timestamp.split('T')[1].split(':')[0])
    wear_factor = hours / 24.0  # 0 to 1 throughout the day
    temp_increase = wear_factor * 20  # Up to 20°C increase
    
    return [
        {"name": "cycle_time_s", "value": round(random.uniform(60, 180), 2), "unit": "s"},
        {"name": "temperature_c", "value": round(base_temp + temp_increase, 2), "unit": "°C"},
        {"name": "vibration_mm_s", "value": round(random.uniform(0.5, 8.0), 2), "unit": "mm/s"},
        {"name": "power_consumption_kw", "value": round(random.uniform(1.5, 12.0), 2), "unit": "kW"},
        {"name": "efficiency_pct", "value": round(efficiency, 2), "unit": "%"},
        {"name": "parts_produced", "value": random.randint(5, 25), "unit": "count"},
        {"name": "downtime_s", "value": random.randint(0, 120), "unit": "s"}
    ]

def main():
    client = mqtt.Client()
    client.connect(MQTT_HOST, MQTT_PORT, 60)
    
    sites = ["plantA", "plantB", "plantC"]
    edges = ["edge01", "edge02", "edge03", "edge04"]
    
    print("🎯 Starting Custom Realistic Data Generator...")
    
    try:
        while True:
            for site in sites:
                for edge in edges:
                    timestamp = datetime.now(timezone.utc).isoformat()
                    
                    payload = {
                        "ts": timestamp,
                        "site_id": site,
                        "edge_id": edge,
                        "source": "machine",
                        "metrics": generate_realistic_machine_data(edge, timestamp)
                    }
                    
                    topic = f"apms/v1/{site}/{edge}/machine"
                    client.publish(topic, json.dumps(payload), qos=1)
                    
                    print(f"📤 {site}/{edge}: {len(payload['metrics'])} metrics")
            
            print("⏳ Waiting 5 seconds...")
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\n🛑 Generator stopped")
        client.disconnect()

if __name__ == "__main__":
    main()
EOF

# Run the custom generator
cd tools && python custom_data_generator.py
```

#### Method 5: Load Testing with Multiple Publishers
```bash
# Create multiple concurrent publishers
cat > load_test.sh << 'EOF'
#!/bin/bash

echo "🔥 Starting Load Test with Multiple Publishers..."

# Start 5 concurrent publishers
for i in {1..5}; do
    docker run --rm --network apms-studio-lite_default \
      -v $(pwd)/tools:/tools \
      -e MQTT_HOST=emqx \
      --name publisher_$i \
      python:3.11-slim \
      bash -c "
        pip install paho-mqtt python-dotenv && 
        cd /tools && 
        python -c '
import json, time, random, paho.mqtt.client as mqtt
client = mqtt.Client()
client.connect(\"emqx\", 1883, 60)
while True:
    payload = {
        \"ts\": time.strftime(\"%Y-%m-%dT%H:%M:%SZ\", time.gmtime()),
        \"site_id\": f\"plant{random.randint(1,3)}\",
        \"edge_id\": f\"edge{random.randint(1,4):02d}\",
        \"source\": \"machine\",
        \"metrics\": [
            {\"name\": \"cycle_time_s\", \"value\": random.uniform(50, 200), \"unit\": \"s\"},
            {\"name\": \"temperature_c\", \"value\": random.uniform(20, 80), \"unit\": \"°C\"}
        ]
    }
    client.publish(f\"apms/v1/{payload[\"site_id\"]}/{payload[\"edge_id\"]}/machine\", json.dumps(payload), qos=1)
    time.sleep(1)
        '" &
done

echo "📊 Load test running... Press Ctrl+C to stop"
trap 'echo "🛑 Stopping load test..."; pkill -f "python.*mqtt"; exit' INT
wait
EOF

chmod +x load_test.sh
./load_test.sh
```

### Data Visualization Verification

#### Check Data Ingestion
```bash
# Monitor ingestor logs in real-time
docker compose logs --no-log-prefix ingestor -f

# Check data volume
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT 
  COUNT(*) as total_metrics,
  COUNT(DISTINCT site_id) as sites,
  COUNT(DISTINCT edge_id) as edges,
  MIN(ts) as earliest,
  MAX(ts) as latest
FROM metrics_raw;"

# Check metric types distribution
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT 
  name,
  COUNT(*) as count,
  ROUND(AVG(val_num), 2) as avg_value,
  ROUND(MIN(val_num), 2) as min_value,
  ROUND(MAX(val_num), 2) as max_value
FROM metrics_raw 
WHERE val_num IS NOT NULL 
GROUP BY name 
ORDER BY count DESC 
LIMIT 10;"
```

#### Verify Grafana Dashboard
```bash
# Check Grafana health
curl -s http://localhost:3300/api/health

# Test dashboard query
curl -s -u admin:admin -X POST "http://localhost:3300/api/ds/query" \
  -H "Content-Type: application/json" \
  -d '{
    "queries": [{
      "refId": "A",
      "datasource": {"type": "postgres", "uid": "PB98DD75A99D8EE48"},
      "rawSql": "SELECT COUNT(*) as total FROM metrics_raw",
      "format": "table"
    }],
    "from": "now-1h",
    "to": "now"
  }'
```

### Performance Metrics to Monitor

#### System Performance
```bash
# Monitor container resources
docker stats ls_ingestor ls_postgres ls_grafana

# Check MQTT message rate
docker compose logs --no-log-prefix ingestor -f | grep "Inserted" | tail -10

# Database performance
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT 
  schemaname, tablename, 
  pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
FROM pg_tables 
WHERE schemaname = 'public' 
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;"
```

#### Data Quality Checks
```bash
# Check for data gaps
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT 
  DATE_TRUNC('minute', ts) as minute,
  COUNT(*) as messages_per_minute
FROM metrics_raw 
WHERE ts >= NOW() - INTERVAL '10 minutes'
GROUP BY DATE_TRUNC('minute', ts)
ORDER BY minute DESC;"

# Validate data ranges
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT 
  name,
  COUNT(*) as total,
  SUM(CASE WHEN val_num < 0 THEN 1 ELSE 0 END) as negative_values,
  SUM(CASE WHEN val_num IS NULL AND val_text IS NULL THEN 1 ELSE 0 END) as null_values
FROM metrics_raw 
GROUP BY name 
ORDER BY total DESC 
LIMIT 10;"
```

### Troubleshooting Data Issues

#### Issue: No Data Appearing in Grafana
```bash
# Check if data is being ingested
docker compose logs ingestor --tail=10

# Verify database connectivity from Grafana
docker exec ls_grafana curl -s http://postgres:5432/ | head -5

# Test direct database query
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT COUNT(*) FROM metrics_raw;"
```

#### Issue: Dashboard Shows Old Data
```bash
# Force dashboard refresh
curl -s -u admin:admin -X POST "http://localhost:3300/api/dashboards/db/apms-studio-lite-manufacturing-analytics-dashboard/recalculate"

# Clear Grafana cache
docker compose restart grafana
```

#### Issue: Performance Degradation
```bash
# Check database indexes
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT 
  indexname, 
  idx_scan, 
  idx_tup_read, 
  idx_tup_fetch 
FROM pg_stat_user_indexes 
WHERE schemaname = 'public';"

# Analyze query performance
docker exec -it ls_postgres psql -U apms -d apms -c "EXPLAIN ANALYZE SELECT * FROM metrics_raw ORDER BY ts DESC LIMIT 100;"
```

### Scaling for High-Volume Testing

#### Database Optimization
```sql
-- Add performance indexes
CREATE INDEX IF NOT EXISTS idx_metrics_ts_name ON metrics_raw (ts DESC, name);
CREATE INDEX IF NOT EXISTS idx_metrics_site_edge ON metrics_raw (site_id, edge_id);
CREATE INDEX IF NOT EXISTS idx_metrics_val_num ON metrics_raw (name, val_num) WHERE val_num IS NOT NULL;
```

#### Ingestor Optimization
```python
# Batch processing for high volume
def batch_insert_metrics(cur, metrics_batch):
    """Insert multiple metrics in a single transaction"""
    # Implementation for batch processing
    pass
```

This comprehensive guide provides multiple methods to generate test data for performance testing and visualization in your APMS-lite system. Choose the method that best fits your testing needs! 🚀

## Support & Resources

### Useful Commands
```bash
# Quick health check
docker compose ps && echo "--- Database ---" && docker exec ls_postgres psql -U apms -d apms -c "SELECT COUNT(*) FROM metrics_raw;"

# Full system reset
docker compose down -v && docker compose up --build -d

# Monitor data flow
docker compose logs --no-log-prefix ingestor -f | grep "Inserted"
```

### Architecture Overview
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Edge Devices  │───▶│   EMQX Broker   │───▶│   Ingestor      │
│   (MQTT Pub)    │    │   (Message Hub) │    │   (Data Proc)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                        │
                                                        ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   PostgreSQL    │◀──▶│   Grafana       │───▶│   Dashboard     │
│   (Data Store)  │    │   (Visualization)│    │   (Analytics)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Contributing

1. Follow the existing code style
2. Add tests for new features
3. Update documentation
4. Ensure all services start correctly

---

**🎉 Congratulations!** You now have a complete, production-ready APMS simulation environment. The system is designed to impress stakeholders with its professional architecture, comprehensive monitoring capabilities, and real-time analytics features.

**Ready for your next demo or development session!** 🚀
