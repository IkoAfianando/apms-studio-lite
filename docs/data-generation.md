# 📊 Data Generation

Learn how to generate test data for APMS Studio Lite using various tools and methods.

## Available Data Generators

| Generator | Purpose | Data Types | Best For |
|-----------|---------|------------|----------|
| `enhanced_data_generator.py` | Complete simulation | System + Production + AI | Full testing |
| `data_generator.py` | Full metrics | System + Machine + Quality | Dashboard testing |
| `custom_data_generator.py` | Machine only | Production metrics | Basic testing |
| `publisher.py` | Manual publishing | Any custom data | Development |

## Quick Data Generation Methods

### Method 1: Ready-to-Use Scripts (Easiest)

```bash
# Generate 50 messages quickly
./quick_data.sh 50

# Monitor data in real-time dashboard
./monitor.sh

# Run performance test (1000 messages)
./performance_test.sh

# Start load test (5 concurrent publishers)
./load_test.sh
```

### Method 2: Advanced Data Generator (Recommended)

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

### Method 3: Batch MQTT Messages

```bash
# Send multiple messages in a loop
for i in {1..50}; do
  docker run --rm --network apms-studio-lite_default \
    efrecon/mqtt-client pub -h emqx -t apms/v1/plantA/edge01/machine \
    -m "{\"ts\":\"2025-09-04T15:$(printf %02d $i):00Z\",\"site_id\":\"plantA\",\"edge_id\":\"edge01\",\"source\":\"machine\",\"metrics\":[{\"name\":\"cycle_time_s\",\"value\":$((RANDOM % 200 + 50)),\"unit\":\"s\"}]}"
  sleep 0.1
done
```

## Enhanced Data Generator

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

## Standard Data Generator

**Generates:**
- ✅ Machine metrics (cycle time, temperature, vibration)
- ✅ System metrics (CPU, memory, disk)
- ✅ Quality metrics (defect rates, accuracy)

**Usage:**
```bash
cd tools
python data_generator.py
```

## Running Data Generators

### Method 1: From Host (Recommended)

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

### Method 2: From Container

```bash
# Copy and run inside ingestor container
docker cp tools/enhanced_data_generator.py ls_ingestor:/tmp/
docker exec -it ls_ingestor bash -c "cd /tmp && python enhanced_data_generator.py"
```

### Method 3: Quick Scripts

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

## Custom Data Publishing

```bash
# Using publisher tool
cd tools
python publisher.py

# Manual MQTT message
docker run --rm --network apms-studio-lite_default \
  efrecon/mqtt-client pub -h emqx -t apms/v1/plantA/edge01/system \
  -m '{"ts":"2025-09-04T10:00:00Z","site_id":"plantA","edge_id":"edge01","source":"system","metrics":[{"name":"cpu_usage_pct","value":65.5,"unit":"%"}]}'
```

## Data Generator Features

### Realistic Data Patterns

#### Enhanced Data Generator (`tools/enhanced_data_generator.py`)

**Multi-Site Simulation:**
- Generates data for plantA, plantB, plantC
- Simulates multiple edge devices per site
- Realistic manufacturing scenarios

**Complete Metrics Coverage:**
- **System Metrics**: CPU usage, memory, disk I/O, network
- **Production Metrics**: Cycle times, efficiency, production rates
- **Quality Metrics**: Defect rates, inspection results
- **AI Metrics**: Inference results, model performance
- **Operational Metrics**: Downtime, maintenance alerts

**Realistic Values:**
- Industry-standard ranges and distributions
- Time-based patterns (peak hours, maintenance windows)
- Correlated metrics (temperature affects efficiency)

#### Standard Data Generator (`tools/data_generator.py`)

**Machine-Focused Data:**
- Cycle time variations
- Temperature fluctuations
- Vibration patterns
- Power consumption
- Efficiency metrics

**Quality Metrics:**
- Defect rates
- Accuracy measurements
- Inspection results

### Custom Data Generator

**For machine-focused testing:**
```bash
cd tools
python custom_data_generator.py
```

**Features:**
- Machine metrics only
- Simpler, more focused data generation
- Good for testing basic data flow

## Performance Testing & Load Generation

### High-Volume Performance Test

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
      -m "{\"ts\":\"2025-09-04T$(date +%H:%M:%S)Z\",\"site_id\":\"$site\",\"edge_id\":\"$edge\",\"source\":\"machine\",\"metrics\":[{\"name\":\"cycle_time_s\",\"value\":$((RANDOM % 150 + 75)),\"unit\":\"s\"},{\"name\":\"temperature_c\",\"value\":$((RANDOM % 40 + 20)),\"unit\":\"°C\"},{\"name\":\"efficiency_pct\",\"value\":$((RANDOM % 20 + 80)),\"unit\":\"%\"}]}"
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

### Load Testing with Multiple Publishers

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

## Data Validation & Verification

### Check Data Ingestion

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

### Verify Data Quality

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

## Custom Data Generation

### Extending Data Generator

```python
# Modify tools/data_generator.py to add new metrics
def generate_custom_metrics(edge_id, timestamp):
    return [
        {"name": "new_metric_name", "value": random.uniform(0, 100), "unit": "units"},
        {"name": "another_metric", "value": "status_ok", "unit": "category"}
    ]
```

### Adding New Sites/Devices

```bash
# Add new site and edge combinations
docker run --rm --network apms-studio-lite_default \
  efrecon/mqtt-client pub -h emqx -t apms/v1/plantD/edge05/machine \
  -m '{"ts":"2025-09-04T15:00:00Z","site_id":"plantD","edge_id":"edge05","source":"machine","metrics":[{"name":"cycle_time_s","value":150.0,"unit":"s"}]}'
```

## Performance Metrics

### System Performance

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

### Data Quality Checks

```bash
# Verify all required metrics for dashboard are present
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT name, COUNT(*) as count
FROM metrics_raw
WHERE name IN ('cpu_usage_pct', 'memory_free_gb', 'disk_read_mb_s', 'disk_write_mb_s', 'cycle_time_s')
GROUP BY name
ORDER BY name;"

# Check data types and ranges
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

## Troubleshooting Data Issues

### No Data Appearing in Grafana

```bash
# Check if data is being ingested
docker compose logs ingestor --tail=10

# Verify database connectivity from Grafana
docker exec ls_grafana curl -s http://postgres:5432/ | head -5

# Test direct database query
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT COUNT(*) FROM metrics_raw;"
```

### Dashboard Shows Old Data

```bash
# Force dashboard refresh
curl -s -u admin:admin -X POST "http://localhost:3300/api/dashboards/db/apms-studio-lite-manufacturing-analytics-dashboard/recalculate"

# Clear Grafana cache
docker compose restart grafana
```

### Performance Degradation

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

## Best Practices

### Data Management
- **Regular Cleanup**: Monitor database size and clean old data as needed
- **Backup Important Data**: Export critical metrics before resetting
- **Monitor Performance**: Watch for high ingestion rates that may impact performance

### Data Quality
- **Validate Ranges**: Ensure metrics are within realistic bounds
- **Check Completeness**: Verify all required metrics are present
- **Monitor Gaps**: Identify missing data periods
- **Test Correlations**: Validate relationships between metrics

### Performance
- **Batch Processing**: For high-volume data, consider batch inserts
- **Index Optimization**: Add indexes for frequently queried fields
- **Resource Monitoring**: Use `docker stats` to monitor container resource usage

## Quick Reference

### Essential Commands
```bash
# Generate quick test data
./quick_data.sh 100

# Run full data generator
cd tools && python data_generator.py

# Check data in database
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT COUNT(*) FROM metrics_raw;"

# Monitor data flow
docker compose logs --no-log-prefix ingestor -f | grep "Inserted"
```

### Data Generator Comparison

| Feature | Enhanced | Standard | Custom |
|---------|----------|----------|--------|
| System Metrics | ✅ | ✅ | ❌ |
| Production Metrics | ✅ | ✅ | ✅ |
| AI Metrics | ✅ | ❌ | ❌ |
| Quality Metrics | ✅ | ✅ | ❌ |
| Multi-site | ✅ | ✅ | ❌ |
| Realistic Patterns | ✅ | ✅ | ❌ |
| Performance | High | Medium | Low |

### Performance Benchmarks

- **Enhanced Generator**: ~50-100 messages/second
- **Standard Generator**: ~30-60 messages/second
- **Custom Generator**: ~20-40 messages/second
- **Batch Processing**: ~200-500 messages/second

## Next Steps

- [Database Seeding](database-seeding.md) - Populate with initial data
- [Services Overview](services-overview.md) - Understand each component
- [Troubleshooting](troubleshooting.md) - Common issues and solutions
