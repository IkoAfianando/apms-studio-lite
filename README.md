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

## Troubleshooting

### Common Issues
- **Port Conflicts:** Ensure 18085 and 3300 are free
- **Database Connection:** Check Postgres health with `docker compose ps`
- **MQTT Connection:** Verify EMQX is running and accessible
- **Data Not Appearing:** Check topic format matches `apms/v1/+/+/+`

### Logs
```bash
# All services
docker compose logs

# Specific service
docker compose logs ingestor
```

## Improvements Made

- **Security:** Environment-based credentials, no hardcoding
- **Reliability:** Reconnection logic, graceful shutdown, health checks
- **Validation:** Pydantic models for payload validation
- **Testing:** Unit tests with pytest
- **Monitoring:** Structured logging with levels
- **Database:** UNIQUE constraints for data integrity

## Contributing

1. Follow the existing code style
2. Add tests for new features
3. Update documentation
4. Ensure all services start correctly
