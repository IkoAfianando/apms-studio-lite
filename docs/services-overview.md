# 🏗️ Services Overview

Detailed overview of each service in the APMS Studio Lite stack and their interactions.

## Architecture Overview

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

## EMQX (MQTT Broker)

**Purpose**: Message broker for IoT data ingestion

### Key Features
- **MQTT 5.0 Support**: Latest MQTT protocol features
- **WebSocket Support**: Browser-based MQTT clients
- **Clustering**: Horizontal scaling capabilities
- **Authentication**: Built-in auth mechanisms
- **Monitoring**: Real-time metrics and dashboards

### Access Points
```bash
# MQTT Broker
Host: emqx (internal) / localhost (external)
Port: 1883 (MQTT) / 8883 (MQTTS)
Web Dashboard: http://localhost:18085
Credentials: admin / public
```

### Configuration
```yaml
# docker-compose.yml
emqx:
  image: emqx/emqx:5.8
  ports:
    - "18085:18083"  # Dashboard
    - "1883:1883"    # MQTT (optional)
  volumes:
    - emqx_data:/opt/emqx/data
  healthcheck:
    test: ["CMD", "emqx_ctl", "status"]
    interval: 30s
    timeout: 10s
    retries: 3
```

### Management Commands
```bash
# Check EMQX status
docker compose exec emqx emqx_ctl status

# View connected clients
docker compose exec emqx emqx_ctl clients list

# View MQTT topics
docker compose exec emqx emqx_ctl topics list

# Monitor subscriptions
docker compose exec emqx emqx_ctl subscriptions list
```

### MQTT Topic Structure
```
apms/v1/{site_id}/{edge_id}/{source}
├── system     # System metrics (CPU, memory, disk)
├── machine    # Machine metrics (cycle time, temperature)
├── production # Production data (rates, efficiency)
├── inference  # AI model results
├── camera     # Camera status and alerts
└── alerts     # System alerts and notifications
```

## PostgreSQL (Database)

**Purpose**: Primary data storage with time-series optimization

### Key Features
- **Time-Series Optimized**: Efficient timestamp-based queries
- **ACID Compliance**: Transaction safety and consistency
- **JSON Support**: Flexible data storage with JSONB
- **Indexing**: Optimized for APMS query patterns
- **Replication Ready**: Supports streaming replication

### Database Schema

#### Core Tables

```sql
-- Time-series metrics data
CREATE TABLE metrics_raw (
    id SERIAL PRIMARY KEY,
    ts TIMESTAMPTZ NOT NULL,
    site_id VARCHAR,
    edge_id VARCHAR,
    source VARCHAR,
    name VARCHAR NOT NULL,
    val_num NUMERIC,
    val_text VARCHAR,
    unit VARCHAR,
    UNIQUE(ts, site_id, edge_id, source, name)
);

-- Production rates data
CREATE TABLE production_rates (
    id SERIAL PRIMARY KEY,
    ts TIMESTAMPTZ NOT NULL,
    site_id VARCHAR NOT NULL,
    machine_id VARCHAR,
    rate_per_hour NUMERIC,
    efficiency_pct NUMERIC
);

-- System alerts
CREATE TABLE system_alerts (
    id SERIAL PRIMARY KEY,
    ts TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    site_id VARCHAR,
    edge_id VARCHAR,
    alert_type VARCHAR NOT NULL,
    severity VARCHAR,
    message TEXT,
    resolved BOOLEAN DEFAULT FALSE
);

-- Machine logs
CREATE TABLE machine_logs (
    id SERIAL PRIMARY KEY,
    ts TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    machine_id VARCHAR NOT NULL,
    log_level VARCHAR,
    message TEXT,
    metadata JSONB
);
```

### Access Configuration
```bash
# Connection Details
Host: postgres (internal) / localhost (external)
Port: 5432
Database: apms
Username: apms
Password: pgpass

# Connection String
postgresql://apms:pgpass@postgres:5432/apms
```

### Database Operations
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
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT ts, site_id, edge_id, name, val_num, unit
FROM metrics_raw
ORDER BY ts DESC
LIMIT 5;"

# Database size
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT pg_size_pretty(pg_database_size('apms')) as database_size;"
```

## Ingestor (Data Processor)

**Purpose**: MQTT message processing and database insertion

### Key Features
- **Real-time Processing**: Sub-second message processing
- **Payload Validation**: Pydantic-based schema validation
- **Error Handling**: Comprehensive error recovery
- **Batch Processing**: Optimized database insertions
- **Health Monitoring**: Built-in health checks

### Architecture
```python
# Core Components
├── app.py              # FastAPI application
├── config.py           # Configuration management
├── database.py         # Database connection and operations
├── mqtt_client.py      # MQTT client implementation
├── message_handler.py  # Message processing logic
├── health.py           # Health check endpoints
└── utils/              # Utility functions
```

### Message Processing Flow

1. **MQTT Subscription**: Connect to EMQX and subscribe to topics
2. **Message Reception**: Receive MQTT messages with QoS 1
3. **Payload Validation**: Validate JSON payload against schemas
4. **Data Transformation**: Convert to database format
5. **Batch Insertion**: Insert data in optimized batches
6. **Error Handling**: Log errors and retry failed operations

### Configuration
```python
# config.py
MQTT_CONFIG = {
    "host": os.getenv("MQTT_HOST", "emqx"),
    "port": int(os.getenv("MQTT_PORT", 1883)),
    "topic": os.getenv("MQTT_TOPIC", "apms/v1/+/+/+"),
    "client_id": "apms_ingestor"
}

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "postgres"),
    "port": int(os.getenv("DB_PORT", 5432)),
    "database": os.getenv("DB_NAME", "apms"),
    "user": os.getenv("DB_USER", "apms"),
    "password": os.getenv("DB_PASSWORD", "pgpass")
}
```

### Monitoring
```bash
# View ingestor logs
docker compose logs -f ingestor

# Check ingestor health
curl http://localhost:8000/health

# Monitor message processing
docker compose logs --no-log-prefix ingestor -f | grep "Inserted"
```

## Grafana (Visualization)

**Purpose**: Real-time dashboards and analytics

### Key Features
- **Real-time Dashboards**: Auto-refreshing visualizations
- **Custom Queries**: SQL-based data exploration
- **Alerting**: Configurable alert rules
- **User Management**: Role-based access control
- **Plugin Ecosystem**: Extensive visualization options

### Pre-configured Dashboard

The APMS dashboard includes 9 panels:

1. **Cycle Time Trends** - Time series of manufacturing cycle times
2. **System Metrics Overview** - Recent data table format
3. **CPU Usage by Edge Device** - Bar chart comparison
4. **Memory Usage Trends** - Multi-series time chart
5. **Disk I/O Performance** - Read/write performance
6. **Metrics Summary** - Total metrics count with thresholds
7. **Active Edge Devices** - Current device count
8. **Data Ingestion Rate** - Messages per minute
9. **Recent Alerts & Status** - Quality and status information

### Data Source Configuration

```yaml
# grafana/provisioning/datasources/postgres.yml
apiVersion: 1
datasources:
  - name: PostgreSQL
    type: postgres
    url: postgres:5432
    database: apms
    user: apms
    password: pgpass
    jsonData:
      sslmode: disable
      maxOpenConns: 100
      maxIdleConns: 100
```

### Dashboard Queries

```sql
-- Cycle Time Trends
SELECT
  ts as time,
  val_num as value,
  CONCAT(site_id, '-', edge_id) as metric
FROM metrics_raw
WHERE name = 'cycle_time_s'
ORDER BY ts;

-- CPU Usage by Edge Device
SELECT
  CONCAT(site_id, '-', edge_id) as device,
  AVG(val_num) as cpu_usage
FROM metrics_raw
WHERE name = 'cpu_usage_pct'
  AND ts >= NOW() - INTERVAL '1 hour'
GROUP BY site_id, edge_id
ORDER BY cpu_usage DESC;
```

### Management
```bash
# Access dashboard
open http://localhost:3300
# Credentials: admin/admin

# Check Grafana health
docker compose exec grafana curl -f http://localhost:3000/api/health

# Reload dashboards
curl -X POST "http://admin:admin@localhost:3300/api/admin/provisioning/dashboards/reload"
```

## API (FastAPI Backend)

**Purpose**: REST API for additional functionality

### Key Features
- **RESTful Endpoints**: Standard HTTP API
- **Automatic Documentation**: OpenAPI/Swagger UI
- **Async Support**: High-performance async operations
- **Validation**: Request/response validation
- **CORS Support**: Cross-origin resource sharing

### Available Endpoints

```python
# app/api/routers/
├── ai.py          # AI model management
├── cameras.py     # Camera operations
├── dashboards.py  # Dashboard management
├── etl.py         # ETL operations
├── events.py      # Event management
├── incidents.py   # Incident tracking
├── ingest.py      # Data ingestion
└── machines.py    # Machine management
```

### API Documentation
```bash
# Access API documentation
open http://localhost:8000/docs

# Alternative JSON format
open http://localhost:8000/openapi.json

# Check API health
curl http://localhost:8000/health
```

### Example API Calls
```bash
# Get system health
curl http://localhost:8000/health

# List machines
curl http://localhost:8000/machines

# Get recent metrics
curl "http://localhost:8000/metrics?limit=10"

# Create incident
curl -X POST http://localhost:8000/incidents \
  -H "Content-Type: application/json" \
  -d '{
    "machine_id": "M001",
    "severity": "high",
    "description": "Machine breakdown"
  }'
```

## Service Interactions

### Data Flow

1. **Data Generation** → Edge devices publish MQTT messages
2. **Message Routing** → EMQX routes messages by topic pattern
3. **Data Processing** → Ingestor validates and transforms messages
4. **Data Storage** → Processed data stored in PostgreSQL
5. **Visualization** → Grafana queries database for dashboards
6. **API Access** → REST API provides additional functionality

### Service Dependencies

```yaml
# docker-compose.yml dependencies
services:
  postgres:
    # No dependencies - starts first

  emqx:
    depends_on:
      - postgres  # For potential auth database

  ingestor:
    depends_on:
      postgres:
        condition: service_healthy
      emqx:
        condition: service_started

  grafana:
    depends_on:
      - postgres

  api:
    depends_on:
      - postgres
```

### Health Checks

```yaml
# Service health checks
postgres:
  healthcheck:
    test: ["CMD-SHELL", "pg_isready -U apms -d apms"]
    interval: 30s
    timeout: 10s
    retries: 3

emqx:
  healthcheck:
    test: ["CMD", "emqx_ctl", "status"]
    interval: 30s
    timeout: 10s
    retries: 3

ingestor:
  healthcheck:
    test: ["CMD", "python", "-c", "import requests; requests.get('http://localhost:8000/health')"]
    interval: 30s
    timeout: 10s
    retries: 3
```

## Monitoring & Troubleshooting

### Service Logs

```bash
# All service logs
docker compose logs -f

# Specific service logs
docker compose logs -f ingestor
docker compose logs -f postgres
docker compose logs -f grafana

# Recent logs with timestamps
docker compose logs --no-log-prefix --tail=20
```

### Resource Monitoring

```bash
# Container resource usage
docker stats ls_ingestor ls_postgres ls_grafana ls_emqx

# Disk usage
docker system df

# Service-specific metrics
docker compose exec postgres psql -U apms -d apms -c "
SELECT schemaname, tablename,
       pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;"
```

### Performance Tuning

#### Database Optimization

```sql
-- Add performance indexes
CREATE INDEX IF NOT EXISTS idx_metrics_ts_name ON metrics_raw (ts DESC, name);
CREATE INDEX IF NOT EXISTS idx_metrics_site_edge ON metrics_raw (site_id, edge_id);
CREATE INDEX IF NOT EXISTS idx_metrics_val_num ON metrics_raw (name, val_num) WHERE val_num IS NOT NULL;

-- Analyze table statistics
ANALYZE metrics_raw;
```

#### Ingestor Optimization

```python
# Batch processing configuration
BATCH_SIZE = 100
BATCH_TIMEOUT = 5  # seconds

# Connection pooling
DB_POOL_SIZE = 10
DB_MAX_OVERFLOW = 20
```

#### EMQX Optimization

```yaml
# emqx.conf
mqtt.max_packet_size = 1MB
mqtt.max_clientid_len = 100
mqtt.max_topic_levels = 10
mqtt.session_expiry_interval = 2h
```

## Scaling Considerations

### Horizontal Scaling

```yaml
# Multiple ingestor instances
services:
  ingestor-1:
    # ... ingestor config
  ingestor-2:
    # ... ingestor config

# Load balancer
  nginx:
    image: nginx:alpine
    ports:
      - "8000:8000"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
```

### Database Scaling

```yaml
# Read replicas
  postgres-replica:
    image: postgres:15
    environment:
      - POSTGRES_USER=apms
      - POSTGRES_PASSWORD=pgpass
      - POSTGRES_DB=apms
    command: >
      bash -c "
      until pg_basebackup --pgdata=/var/lib/postgresql/data -R --slot=replication_slot --host=postgres --port=5432 -U replicator
      do
        echo 'Waiting for master to connect...'
        sleep 1s
      done
      exec postgres
      "
```

### EMQX Clustering

```yaml
# EMQX cluster configuration
services:
  emqx-1:
    environment:
      - EMQX_CLUSTER__DISCOVERY_STRATEGY=static
      - EMQX_CLUSTER__STATIC__SEEDS=emqx-1,emqx-2
  emqx-2:
    environment:
      - EMQX_CLUSTER__DISCOVERY_STRATEGY=static
      - EMQX_CLUSTER__STATIC__SEEDS=emqx-1,emqx-2
```

## Security Considerations

### Network Security

```yaml
# Internal network
networks:
  internal:
    driver: bridge
    internal: true

# External access control
services:
  emqx:
    networks:
      - internal
      - default  # Only expose necessary ports
```

### Authentication & Authorization

```yaml
# EMQX authentication
environment:
  - EMQX_AUTH__USER__1__USERNAME=admin
  - EMQX_AUTH__USER__1__PASSWORD=secure_password

# Database security
environment:
  - POSTGRES_PASSWORD=secure_db_password
  - POSTGRES_USER=apms_user
```

### API Security

```python
# API authentication middleware
from fastapi.security import HTTPBasic, HTTPBasicCredentials

security = HTTPBasic()

@app.middleware("http")
async def authenticate(request: Request, call_next):
    # Authentication logic
    pass
```

## Backup & Recovery

### Database Backup

```bash
# Automated backup
docker exec ls_postgres pg_dump -U apms -d apms > backup_$(date +%Y%m%d_%H%M%S).sql

# Compressed backup
docker exec ls_postgres pg_dump -U apms -d apms | gzip > backup_$(date +%Y%m%d_%H%M%S).sql.gz
```

### Configuration Backup

```bash
# Backup volumes
docker run --rm -v apms-postgres_data:/data -v $(pwd)/backup:/backup alpine tar czf /backup/postgres_data_$(date +%Y%m%d).tar.gz -C /data .

# Backup Grafana dashboards
docker exec ls_grafana tar czf /tmp/grafana_backup.tar.gz -C /var/lib/grafana .
docker cp ls_grafana:/tmp/grafana_backup.tar.gz ./backup/
```

## Quick Reference

### Service Status Check

```bash
# All services
docker compose ps

# Service health
docker compose exec postgres pg_isready -U apms -d apms
docker compose exec emqx emqx_ctl status
curl -f http://localhost:8000/health
curl -f http://localhost:3300/api/health
```

### Essential Commands

```bash
# Start all services
docker compose up -d

# View logs
docker compose logs -f ingestor

# Access services
# EMQX: http://localhost:18085
# Grafana: http://localhost:3300
# API: http://localhost:8000/docs

# Database access
docker exec -it ls_postgres psql -U apms -d apms

# Restart specific service
docker compose restart ingestor
```

### Troubleshooting Checklist

1. ✅ **Services Running**: `docker compose ps`
2. ✅ **Network Connectivity**: `docker network ls`
3. ✅ **Database Connection**: Test with psql
4. ✅ **MQTT Connection**: Check EMQX clients
5. ✅ **Data Flow**: Monitor ingestor logs
6. ✅ **Dashboard Access**: Check Grafana datasource

## Next Steps

- [Troubleshooting](troubleshooting.md) - Common issues and solutions
- [Development](development.md) - Local development setup
- [API Reference](api-reference.md) - Complete API documentation
