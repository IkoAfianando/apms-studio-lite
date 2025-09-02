# APMS Studio Lite - Local Simulator

A local development environment for simulating the APMS (Advanced Process Monitoring System) data flow: MQTT → EMQX → Ingestor → Postgres → Grafana.

## Overview

This simulator replicates the production APMS architecture on your local machine, allowing safe testing of the entire data pipeline before deploying to factory servers. It reduces risk, speeds up iteration, and ensures alignment with the overall APMS plan.

### Architecture

```
[MQTT Publisher] → [EMQX Broker] → [Ingestor Service] → [Postgres DB] → [Grafana Dashboard]
     ↑                    ↑                ↑                     ↑              ↑
   Test Data         Message Broker    Data Processing     Data Storage   Visualization
```

## Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local testing)
- Git

## Quick Start

1. **Clone and Setup:**
   ```bash
   git clone <repository-url>
   cd apms-studio-lite
   ```

2. **Start Services:**
   ```bash
   docker compose up --build -d
   ```

3. **Verify Services:**
   - EMQX Dashboard: http://localhost:18085 (admin/public)
   - **Grafana Dashboard: http://localhost:3300 (admin/admin)** - *Auto-configured with APMS dashboard!*
   - Postgres: Accessible via `docker exec -it ls_postgres psql -U apms -d apms`

4. **View Pre-configured Dashboard:**
   - Open http://localhost:3300
   - Login with admin/admin
   - Navigate to "APMS Studio Lite - Manufacturing Analytics Dashboard"
   - The dashboard will automatically display real-time metrics!

5. **Generate Sample Data (Optional):**
   ```bash
   cd tools
   python data_generator.py
   ```
   This will generate diverse manufacturing metrics across multiple sites and edge devices.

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
- **Config:** Standard EMQX 5.8 with MQTT over port 1883 (internal only)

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
The `tools/data_generator.py` script provides comprehensive test data:

```bash
cd tools
python data_generator.py
```

**Features:**
- **Multi-Site Simulation:** Generates data for plantA, plantB, plantC
- **Multi-Edge Devices:** Simulates edge01, edge02, edge03, edge04
- **Diverse Metrics:**
  - Machine metrics (cycle time, temperature, vibration, power)
  - System metrics (CPU, memory, disk I/O, network)
  - Quality metrics (defect rates, inspection results)
- **Realistic Values:** Industry-standard ranges and distributions
- **Continuous Generation:** Runs indefinitely with 10-second intervals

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
**Solution:**
```bash
# Generate test data
docker run --rm --network apms-studio-lite_default \
  efrecon/mqtt-client pub -h emqx -t apms/v1/plantA/edge01/machine \
  -m '{"ts":"2025-09-02T15:00:00Z","site_id":"plantA","edge_id":"edge01","source":"machine","metrics":[{"name":"cycle_time_s","value":120.5,"unit":"s"}]}'

# Check if data was ingested
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT * FROM metrics_raw LIMIT 5;"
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

#### Issue: Database Connection Failed
**Solution:**
```bash
# Check PostgreSQL logs
docker compose logs postgres

# Verify database is accessible
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT version();"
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
# Check data quality
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT
  COUNT(*) as total_metrics,
  COUNT(DISTINCT site_id) as sites,
  COUNT(DISTINCT edge_id) as edges,
  MIN(ts) as earliest_data,
  MAX(ts) as latest_data
FROM metrics_raw;"

# Verify data types
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT
  name,
  COUNT(*) as count,
  AVG(val_num) as avg_value,
  MIN(val_num) as min_value,
  MAX(val_num) as max_value
FROM metrics_raw
WHERE val_num IS NOT NULL
GROUP BY name
ORDER BY count DESC
LIMIT 10;"
```

## Improvements Made

- **Security:** Environment-based credentials, no hardcoding
- **Reliability:** Reconnection logic, graceful shutdown, health checks
- **Validation:** Pydantic models for payload validation
- **Testing:** Unit tests with pytest
- **Monitoring:** Structured logging with levels
- **Database:** UNIQUE constraints for data integrity

## Customization & Extension

### Adding New Metrics
```bash
# Send custom metrics via MQTT
docker run --rm --network apms-studio-lite_default \
  efrecon/mqtt-client pub -h emqx -t apms/v1/plantA/edge01/custom \
  -m '{
    "ts": "2025-09-02T15:00:00Z",
    "site_id": "plantA",
    "edge_id": "edge01",
    "source": "custom",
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
