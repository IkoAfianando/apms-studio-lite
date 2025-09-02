# SOP: APMS Studio Lite - Enhanced Local Simulator Setup

## Purpose

To simulate the complete APMS edge-to-cloud data flow locally on a developer machine with comprehensive performance testing and monitoring capabilities. This enhanced simulator validates the entire chain (MQTT → EMQX → Ingestor → Postgres → Grafana) while providing production-ready testing tools, real-time monitoring, and multiple data generation strategies. It reduces risk, speeds up iteration, ensures alignment with the overall APMS plan, and provides a professional demonstration environment for stakeholders.

## 1. Repository Setup & Enhanced Features

### Commands:
```bash
mkdir ~/apms-studio-lite && cd ~/apms-studio-lite
git init
mkdir ingestor sql tools grafana/provisioning/datasources grafana/provisioning/dashboards
touch docker-compose.yml ingestor/Dockerfile ingestor/requirements.txt ingestor/app.py sql/init.sql README.md
# Enhanced files for comprehensive testing
touch monitor.sh performance_test.sh load_test.sh quick_data.sh tools/data_generator.py tools/custom_data_generator.py
```

### Enhanced Features Added:
- **Performance Testing Suite**: Multiple data generation methods for comprehensive testing
- **Real-time Monitoring**: `monitor.sh` dashboard with health checks and metrics analysis
- **Load Testing**: `load_test.sh` with concurrent publishers for stress testing
- **Custom Data Generators**: Realistic manufacturing data patterns with wear simulation
- **Health Monitoring**: Automated service health checks and troubleshooting
- **Comprehensive Documentation**: Detailed guides, troubleshooting, and best practices

### Importance:
Keeps simulation isolated from production, provides reference for developers, and includes professional-grade testing tools for stakeholder demonstrations.

## 2. Enhanced Local Services (via Docker Compose)

### Commands:
```bash
# Start all services with health monitoring
docker compose up --build -d

# Monitor service health in real-time
./monitor.sh

# Stop and clean up (removes all data)
docker compose down -v

# Quick service restart
docker compose restart
```

### Enhanced Service Architecture:

#### EMQX (MQTT Broker)
- **Purpose**: Factory's MQTT broker for field data ingress
- **Access**: http://localhost:18085 (admin/public)
- **Enhanced Features**: Auto-provisioned with APMS topics, connection monitoring

#### Postgres (Core Database)
- **Purpose**: Structured event storage with time-series optimization
- **Access**: `docker exec -it ls_postgres psql -U apms -d apms`
- **Enhanced Features**:
  - Optimized indexes for time-series queries
  - Comprehensive schema with constraints
  - Performance monitoring capabilities

#### Ingestor (Data Processing)
- **Purpose**: Custom microservice translating MQTT events into DB writes
- **Monitoring**: `docker compose logs --no-log-prefix ingestor -f`
- **Enhanced Features**:
  - Real-time health monitoring
  - Comprehensive error handling
  - Batch processing capabilities
  - Structured logging with performance metrics

#### Grafana (Analytics Dashboard)
- **Purpose**: Professional reporting/monitoring dashboards for client visibility
- **Access**: http://localhost:3300 (admin/admin)
- **Enhanced Features**:
  - Auto-provisioned PostgreSQL datasource
  - Pre-configured APMS manufacturing dashboard (9 panels)
  - Real-time metrics visualization
  - Custom query capabilities

### Service Health Monitoring:
```bash
# Real-time health dashboard
./monitor.sh

# Individual service health
docker compose ps
docker inspect ls_ingestor --format='{{.State.Health.Status}}'
```

## 3. Enhanced Data Flow Overview & Testing

### 1) Advanced Data Generation Methods

#### Quick Data Generation:
```bash
# Generate 50 messages instantly
./quick_data.sh 50

# Performance test (1000 messages with concurrency)
./performance_test.sh

# Load test (5 concurrent publishers)
./load_test.sh

# Custom realistic data with manufacturing patterns
cd tools && python custom_data_generator.py
```

#### Manual MQTT Publishing:
```bash
# Single comprehensive metric
docker run --rm --network apms-studio-lite_default \
  efrecon/mqtt-client pub -h emqx -t apms/v1/plantA/edge01/machine \
  -m '{
    "ts": "2025-09-02T15:30:00Z",
    "site_id": "plantA",
    "edge_id": "edge01",
    "source": "machine",
    "metrics": [
      {"name": "cycle_time_s", "value": 125.5, "unit": "s"},
      {"name": "temperature_c", "value": 45.2, "unit": "°C"},
      {"name": "efficiency_pct", "value": 87.3, "unit": "%"}
    ]
  }'
```

### 2) EMQX Broker Validation
**Access**: http://localhost:18085 (admin/public)

**Enhanced Monitoring**:
```bash
# Check active connections and topics
curl -u admin:public http://localhost:18083/api/v5/connections | jq '.data | length'
curl -u admin:public http://localhost:18083/api/v5/topics | jq '.data[] | select(.topic | contains("apms"))'
```

### 3) Ingestor Validation
```bash
# Real-time monitoring
docker compose logs --no-log-prefix ingestor -f

# Performance metrics
docker compose logs ingestor | grep "Inserted" | tail -10
```

### 4) Postgres Data Validation
```bash
# Enhanced data analysis
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT
  COUNT(*) as total_metrics,
  COUNT(DISTINCT site_id) as sites,
  COUNT(DISTINCT edge_id) as edges,
  MIN(ts) as earliest,
  MAX(ts) as latest
FROM metrics_raw;"

# Metrics distribution analysis
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT
  name,
  COUNT(*) as count,
  ROUND(AVG(val_num)::numeric, 2) as avg_value,
  ROUND(MIN(val_num)::numeric, 2) as min_value,
  ROUND(MAX(val_num)::numeric, 2) as max_value
FROM metrics_raw
WHERE val_num IS NOT NULL
GROUP BY name
ORDER BY count DESC
LIMIT 10;"
```

### 5) Grafana Dashboard Validation
**Access**: http://localhost:3300 (admin/admin)

**Pre-configured Dashboard Features**:
- **Total Metrics Count**: Real-time data volume monitoring
- **Cycle Time Trends**: Time-series analysis of machine performance
- **Temperature Monitoring**: Equipment health tracking
- **Efficiency Overview**: Production efficiency metrics
- **Site Performance**: Multi-site comparison
- **Real-time Metrics**: Live data streaming
- **Data Quality**: Validation and completeness checks
- **System Health**: Service status monitoring
- **Performance KPIs**: Key manufacturing indicators

## 4. Performance Testing & Monitoring Suite

### Real-time Monitoring Dashboard:
```bash
./monitor.sh
```
**Features**:
- Service health status
- Data statistics (total metrics, sites, edges)
- Recent metrics display
- Metrics distribution analysis
- Ingestor activity logs
- Quick action commands

### Performance Testing Scenarios:

#### High-Volume Testing:
```bash
# 1000 messages with controlled concurrency
./performance_test.sh
```

#### Load Testing:
```bash
# 5 concurrent publishers running continuously
./load_test.sh
```

#### Custom Data Generation:
```bash
# Realistic manufacturing data with patterns
cd tools && python custom_data_generator.py
```

### Data Quality Validation:
```bash
# Check data gaps and completeness
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT
  DATE_TRUNC('minute', ts) as minute,
  COUNT(*) as messages_per_minute
FROM metrics_raw
WHERE ts >= NOW() - INTERVAL '10 minutes'
GROUP BY DATE_TRUNC('minute', ts)
ORDER BY minute DESC;"
```

## 5. Enhanced Troubleshooting & Known Issues

### Service Health Issues:
```bash
# Check all service health
./monitor.sh

# Restart unhealthy services
docker compose restart ingestor

# Full system reset
docker compose down -v && docker compose up --build -d
```

### Data Flow Issues:
```bash
# Verify MQTT connectivity
docker run --rm --network apms-studio-lite_default efrecon/mqtt-client pub -h emqx -t test -m "test"

# Check ingestor processing
docker compose logs ingestor --tail=20

# Validate database connectivity
docker exec ls_postgres psql -U apms -d apms -c "SELECT 1;"
```

### Performance Issues:
```bash
# Monitor resource usage
docker stats ls_ingestor ls_postgres ls_grafana

# Check database performance
docker exec -it ls_postgres psql -U apms -d apms -c "EXPLAIN ANALYZE SELECT * FROM metrics_raw ORDER BY ts DESC LIMIT 100;"
```

### Known Issues & Fixes:
- **Port collisions**: Fixed by remapping (EMQX:18085, Grafana:3300)
- **Postgres ON CONFLICT**: Fixed by adding UNIQUE constraint on (ts, site_id, edge_id, name)
- **Paho-MQTT mismatch**: Fixed by pinning paho-mqtt==2.1.0
- **Health check failures**: Fixed by using direct psycopg2 connection string
- **PostgreSQL ROUND function**: Fixed by using ::numeric casting
- **Docker exec interactive issues**: Fixed by removing -it flags in scripts

## 6. Advanced Features & Best Practices

### Data Generation Strategies:
1. **Quick Testing**: Use `./quick_data.sh` for rapid validation
2. **Performance Testing**: Use `./performance_test.sh` for load testing
3. **Realistic Simulation**: Use `custom_data_generator.py` for production-like data
4. **Continuous Load**: Use `./load_test.sh` for sustained testing

### Monitoring Best Practices:
1. **Regular Health Checks**: Run `./monitor.sh` frequently during development
2. **Log Analysis**: Monitor ingestor logs for processing errors
3. **Data Quality**: Validate metrics distribution and ranges
4. **Performance Metrics**: Track ingestion rates and system resources

### Scaling Considerations:
```bash
# Database optimization for high volume
docker exec -it ls_postgres psql -U apms -d apms -c "
CREATE INDEX IF NOT EXISTS idx_metrics_ts_name ON metrics_raw (ts DESC, name);
CREATE INDEX IF NOT EXISTS idx_metrics_site_edge ON metrics_raw (site_id, edge_id);"
```

## 7. Why This Enhanced Simulator Matters for the Overall Plan

### Development Benefits:
- **Comprehensive Testing Environment**: Multiple data generation methods for thorough validation
- **Real-time Monitoring**: Professional monitoring dashboard for development insights
- **Performance Validation**: Load testing capabilities to ensure production readiness
- **Error Simulation**: Safe environment to test failure modes and edge cases

### Business Benefits:
- **Stakeholder Demonstrations**: Professional-grade simulator for client presentations
- **Risk Reduction**: Comprehensive testing before factory deployment
- **Training Environment**: Safe space for new engineers to learn APMS architecture
- **Integration Validation**: Ensures all components work together seamlessly

### Production Readiness:
- **Schema Validation**: Confirms MQTT and database schemas match production
- **Performance Benchmarking**: Establishes baseline performance metrics
- **Monitoring Standards**: Defines monitoring and alerting requirements
- **Documentation**: Provides comprehensive guides for operations team

### Quality Assurance:
- **Automated Testing**: Scripts for consistent testing scenarios
- **Data Quality Checks**: Validation of data completeness and accuracy
- **Health Monitoring**: Proactive identification of system issues
- **Troubleshooting Guides**: Quick resolution of common problems

This enhanced APMS Studio Lite simulator transforms local development into a production-ready testing environment, ensuring the highest quality deployment to factory servers while providing professional demonstration capabilities for stakeholders.
