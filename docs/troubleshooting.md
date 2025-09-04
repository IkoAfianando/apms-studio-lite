# 🔍 Troubleshooting

Common issues and solutions for APMS Studio Lite.

## Common Issues

### "No data" in Grafana Dashboard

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

### Services Won't Start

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

### MQTT Connection Refused

**Symptoms**: Data generators fail with connection errors

**Solutions**:

```bash
# 1. Expose MQTT port
# Edit docker-compose.yml, add under emqx ports:
# - "1883:1883"

# 2. Restart EMQX
docker compose restart emqx

# 3. Update environment
echo "MQTT_HOST=localhost" >> .env

# 4. Test connection
docker run --rm --network apms-studio-lite_default efrecon/mqtt-client pub -h emqx -t test -m "test"
```

### Database Connection Issues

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

## Performance Issues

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

## Data Verification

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

## Service-Specific Issues

### EMQX Issues

#### EMQX Won't Start

```bash
# Check EMQX logs
docker compose logs emqx

# Check EMQX configuration
docker compose exec emqx emqx_ctl status

# Restart EMQX
docker compose restart emqx

# Check port conflicts
sudo lsof -i :18085
sudo lsof -i :1883
```

#### MQTT Connection Issues

```bash
# Test MQTT connection from host
docker run --rm --network apms-studio-lite_default \
  efrecon/mqtt-client pub -h emqx -t test/topic -m "test message"

# Test MQTT connection from container
docker exec -it ls_ingestor python -c "
import paho.mqtt.client as mqtt
client = mqtt.Client()
try:
    client.connect('emqx', 1883, 60)
    print('MQTT connection successful')
    client.disconnect()
except Exception as e:
    print(f'MQTT connection failed: {e}')
"

# Check EMQX clients
docker compose exec emqx emqx_ctl clients list
```

### PostgreSQL Issues

#### Database Connection Failed

```bash
# Check database status
docker compose exec postgres pg_isready -U apms -d apms

# Test database connection
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT version();"

# Check database logs
docker compose logs postgres

# Reset database
docker compose down -v
docker compose up --build -d postgres
sleep 30
```

#### Database Performance Issues

```bash
# Check database size
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT pg_size_pretty(pg_database_size('apms')) as database_size;"

# Check table sizes
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT schemaname, tablename,
       pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;"

# Check indexes
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT indexname, idx_scan, idx_tup_read, idx_tup_fetch
FROM pg_stat_user_indexes
WHERE schemaname = 'public';"
```

### Ingestor Issues

#### Ingestor Not Processing Messages

```bash
# Check ingestor logs
docker compose logs --no-log-prefix ingestor -f

# Check ingestor health
curl http://localhost:8000/health

# Restart ingestor
docker compose restart ingestor

# Check MQTT subscription
docker compose logs ingestor | grep "Subscribed"
```

#### Python Errors in Ingestor

```bash
# Check Python dependencies
docker exec ls_ingestor pip list

# Check Python version
docker exec ls_ingestor python --version

# View detailed error logs
docker compose logs --no-log-prefix ingestor -f | grep -i error
```

### Grafana Issues

#### Grafana Shows Authentication Errors

```bash
# Reset Grafana data
docker compose down -v
docker compose up --build -d

# Wait 30 seconds for services to initialize
sleep 30

# Access Grafana
open http://localhost:3300
```

#### Grafana Can't Connect to Database

```bash
# Test database connection from Grafana
docker exec ls_grafana curl -f http://postgres:5432/

# Check Grafana logs
docker compose logs grafana

# Reload Grafana configuration
curl -X POST "http://admin:admin@localhost:3300/api/admin/provisioning/datasources/reload"
```

#### Dashboard Not Loading

```bash
# Check dashboard JSON
docker exec ls_grafana cat /var/lib/grafana/dashboards/apms-dashboard.json | head -20

# Reload dashboards
curl -X POST "http://admin:admin@localhost:3300/api/admin/provisioning/dashboards/reload"

# Check dashboard permissions
curl -u admin:admin "http://localhost:3300/api/dashboards/uid/apms-dashboard"
```

## Docker Issues

### Docker Compose Problems

#### Services Not Starting

```bash
# Check Docker version
docker --version
docker compose version

# Check Docker daemon
sudo systemctl status docker

# Restart Docker daemon
sudo systemctl restart docker

# Check disk space
df -h
```

#### Port Conflicts

```bash
# Check port usage
sudo lsof -i :3300
sudo lsof -i :18085
sudo lsof -i :1883
sudo lsof -i :5432
sudo lsof -i :8000

# Find process using port
sudo netstat -tulpn | grep :3300

# Kill conflicting process
sudo kill -9 <PID>
```

#### Permission Issues

```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Logout and login again, or:
newgrp docker

# Check Docker permissions
docker run hello-world
```

### Volume Issues

#### Data Persistence Problems

```bash
# Check Docker volumes
docker volume ls

# Inspect volume
docker volume inspect apms-postgres_data

# Clean volumes
docker compose down -v
docker volume prune
```

## Network Issues

### Container Networking

#### Containers Can't Communicate

```bash
# Check Docker networks
docker network ls

# Inspect network
docker network inspect apms-studio-lite_default

# Test connectivity between containers
docker exec ls_ingestor ping postgres
docker exec ls_ingestor ping emqx
```

#### Host-Container Communication

```bash
# Test host to container
curl http://localhost:3300
curl http://localhost:18085
curl http://localhost:8000

# Check firewall
sudo ufw status

# Disable firewall temporarily for testing
sudo ufw disable
```

## Data Issues

### Data Not Appearing in Database

```bash
# Check ingestor processing
docker compose logs --no-log-prefix ingestor -f | tail -20

# Test manual data insertion
docker exec -it ls_postgres psql -U apms -d apms -c "
INSERT INTO metrics_raw (ts, site_id, edge_id, source, name, val_num, unit)
VALUES (NOW(), 'test', 'test', 'test', 'test_metric', 42.0, 'units');"

# Check data
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT * FROM metrics_raw ORDER BY ts DESC LIMIT 5;"
```

### Data Quality Issues

```bash
# Check for NULL values
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT name, COUNT(*) as total,
       SUM(CASE WHEN val_num IS NULL THEN 1 ELSE 0 END) as null_values
FROM metrics_raw
GROUP BY name
ORDER BY null_values DESC;"

# Check data ranges
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT name, MIN(val_num), MAX(val_num), AVG(val_num)
FROM metrics_raw
WHERE val_num IS NOT NULL
GROUP BY name;"
```

## Performance Troubleshooting

### High CPU Usage

```bash
# Monitor container CPU
docker stats --no-stream

# Check service logs for errors
docker compose logs --tail=50

# Restart problematic service
docker compose restart <service_name>
```

### High Memory Usage

```bash
# Monitor memory usage
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}"

# Check for memory leaks
docker compose logs | grep -i "memory\|leak"

# Restart services
docker compose restart
```

### Slow Performance

```bash
# Check database query performance
docker exec -it ls_postgres psql -U apms -d apms -c "EXPLAIN ANALYZE SELECT * FROM metrics_raw ORDER BY ts DESC LIMIT 100;"

# Add performance indexes
docker exec -it ls_postgres psql -U apms -d apms -c "
CREATE INDEX IF NOT EXISTS idx_metrics_ts ON metrics_raw (ts DESC);
CREATE INDEX IF NOT EXISTS idx_metrics_name ON metrics_raw (name);"

# Check disk I/O
iostat -x 1 5
```

## Advanced Troubleshooting

### Log Analysis

```bash
# Search for specific errors
docker compose logs | grep -i error

# Filter logs by time
docker compose logs --since "1h"

# Follow logs with timestamps
docker compose logs -f --no-log-prefix
```

### System Resource Monitoring

```bash
# System overview
top -b -n 1

# Disk I/O statistics
iostat -x 1 5

# Network statistics
netstat -i

# Docker system info
docker system info
```

### Database Maintenance

```bash
# Analyze tables
docker exec -it ls_postgres psql -U apms -d apms -c "ANALYZE;"

# Vacuum database
docker exec -it ls_postgres psql -U apms -d apms -c "VACUUM;"

# Reindex database
docker exec -it ls_postgres psql -U apms -d apms -c "REINDEX DATABASE apms;"
```

## Recovery Procedures

### Complete System Reset

```bash
# Stop all services
docker compose down

# Remove all data
docker compose down -v

# Remove images
docker compose down --rmi all

# Clean Docker system
docker system prune -a

# Restart fresh
docker compose up --build -d
```

### Database Recovery

```bash
# Backup current data
docker exec ls_postgres pg_dump -U apms -d apms > backup.sql

# Reset database
docker compose down -v
docker compose up -d postgres

# Wait for database
sleep 30

# Restore data
docker exec -i ls_postgres psql -U apms -d apms < backup.sql
```

### Service Recovery

```bash
# Restart specific service
docker compose restart <service_name>

# Rebuild specific service
docker compose up --build -d <service_name>

# Check service health
docker compose ps
```

## Diagnostic Scripts

### System Health Check

```bash
#!/bin/bash
echo "🔍 APMS System Health Check"
echo "=========================="

# Check Docker
echo "🐳 Docker Status:"
docker --version
docker compose version
docker system info | head -5

# Check services
echo -e "\n🏗️ Service Status:"
docker compose ps

# Check ports
echo -e "\n🔌 Port Status:"
netstat -tulpn | grep -E "(3300|18085|1883|5432|8000)" || echo "Some ports not found"

# Check resources
echo -e "\n💾 Resource Usage:"
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}"

# Check database
echo -e "\n🗄️ Database Status:"
docker compose exec -T postgres pg_isready -U apms -d apms 2>/dev/null && echo "✅ Database ready" || echo "❌ Database not ready"

# Check data
echo -e "\n📊 Data Status:"
docker compose exec -T postgres psql -U apms -d apms -c "SELECT COUNT(*) FROM metrics_raw;" 2>/dev/null || echo "❌ Cannot query database"

echo -e "\n✅ Health check complete"
```

### Performance Monitor

```bash
#!/bin/bash
echo "📈 Performance Monitor"
echo "===================="

while true; do
    echo "$(date): CPU: $(top -bn1 | grep "Cpu(s)" | sed "s/.*, *\([0-9.]*\)%* id.*/\1/" | awk '{print 100 - $1"%"}') | Memory: $(free | grep Mem | awk '{printf "%.2f%", $3/$2 * 100.0}')"
    sleep 5
done
```

## Support Resources

### Useful Commands Reference

```bash
# Quick system check
docker compose ps && echo "--- Database ---" && docker exec ls_postgres psql -U apms -d apms -c "SELECT COUNT(*) FROM metrics_raw;"

# Full system reset
docker compose down -v && docker compose up --build -d

# Monitor data flow
docker compose logs --no-log-prefix ingestor -f | grep "Inserted"

# Check all logs
docker compose logs -f

# Database maintenance
docker exec -it ls_postgres psql -U apms -d apms -c "VACUUM ANALYZE;"
```

### Common Error Patterns

| Error Pattern | Likely Cause | Solution |
|---------------|--------------|----------|
| `Connection refused` | Service not started | Check `docker compose ps` |
| `No data` | Data not generated | Run `./quick_data.sh 100` |
| `Port already in use` | Port conflict | Change ports in docker-compose.yml |
| `Authentication failed` | Wrong credentials | Check .env file |
| `Out of memory` | Insufficient RAM | Increase memory or reduce services |

## Next Steps

If you can't resolve an issue:

1. **Collect Information**:
   - `docker compose logs > logs.txt`
   - `docker compose ps`
   - `docker stats`

2. **Check GitHub Issues**:
   - Search for similar problems
   - Create new issue with logs

3. **Community Support**:
   - Docker forums
   - PostgreSQL mailing lists
   - Grafana community

4. **Professional Support**:
   - Contact maintainers
   - Commercial support options

## Prevention

### Best Practices

1. **Regular Backups**:
   ```bash
   # Daily backup script
   docker exec ls_postgres pg_dump -U apms -d apms > backup_$(date +%Y%m%d).sql
   ```

2. **Monitor Resources**:
   ```bash
   # Set up monitoring
   docker stats --no-stream > resource_log.txt
   ```

3. **Log Rotation**:
   ```bash
   # Clean old logs
   docker compose logs --tail=0 > /dev/null
   ```

4. **Update Regularly**:
   ```bash
   # Update images
   docker compose pull
   docker compose up --build -d
   ```

5. **Test Changes**:
   ```bash
   # Test in development environment first
   docker compose -f docker-compose.dev.yml up -d
   ```
