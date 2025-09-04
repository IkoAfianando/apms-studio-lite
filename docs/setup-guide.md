# 📚 Complete Setup Guide

This guide provides detailed step-by-step instructions for setting up APMS Studio Lite.

## Step 1: Clone Repository

```bash
# Clone the repository
git clone https://github.com/IkoAfianando/apms-studio-lite
cd apms-studio-lite

# Verify contents
ls -la
```

## Step 2: Environment Configuration

### Option A: Use Existing .env (Recommended)

The project comes with a pre-configured `.env` file:

```bash
# Check if .env exists
ls -la .env

# If it exists, you're ready to go!
# If not, copy from example:
cp .env.example .env
```

### Option B: Manual Configuration

Copy the example file and customize:

```bash
cp .env.example .env
```

Edit `.env` with your preferred settings:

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

### Environment Files Reference

| File | Purpose | When to Use |
|------|---------|-------------|
| `.env` | Production/local settings | Always use this for running services |
| `.env.example` | Template with defaults | Copy to create your `.env` |

## Step 3: Start Services

```bash
# Start all services in background
docker compose up --build -d

# Wait for services to be healthy (2-3 minutes)
# Monitor progress:
docker compose logs -f --tail=10
```

## Step 4: Verify Services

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

## Step 5: Access Interfaces

| Service | URL | Credentials | Purpose |
|---------|-----|-------------|---------|
| **Grafana** | http://localhost:3300 | admin/admin | Main dashboard |
| **EMQX** | http://localhost:18085 | admin/public | MQTT monitoring |
| **API** | http://localhost:8000 | - | REST API (if needed) |

## Step 6: Generate Sample Data

Choose one of these options:

### Option A: Quick Data Generation (Recommended)

```bash
# Generate 100 sample records quickly
./quick_data.sh 100
```

### Option B: Enhanced Data Generator

```bash
# Run the comprehensive data generator
python tools/enhanced_data_generator.py
```

### Option C: Manual Data Generation

```bash
# From host (requires MQTT port exposure)
MQTT_HOST=localhost python tools/data_generator.py

# Or from container (always works)
docker cp tools/data_generator.py ls_ingestor:/tmp/
docker exec -it ls_ingestor bash -c "cd /tmp && python data_generator.py"
```

## Step 7: View Dashboard

1. **Open Grafana**: http://localhost:3300
2. **Login**: admin / admin
3. **Navigate**: Dashboards → "APMS Studio Lite - Manufacturing Analytics Dashboard"
4. **Enjoy**: Real-time data visualization!

## Advanced Setup Options

### For Local Development

```bash
# Use localhost for MQTT when running generators from host
MQTT_HOST=localhost
MQTT_PORT=1883

# Use local database
DATABASE_URL=postgresql://apms:pgpass@localhost:5432/apms
```

### For Docker Environment

```bash
# Use service names for inter-container communication
MQTT_HOST=emqx
DATABASE_URL=postgresql://apms:pgpass@postgres:5432/apms
```

### Exposing MQTT Port to Host

To run data generators from your host machine, expose the MQTT port:

1. **Edit docker-compose.yml**:
   ```yaml
   emqx:
     # ... existing config ...
     ports:
       - "18085:18083"  # Dashboard
       - "1883:1883"    # MQTT broker (add this line)
   ```

2. **Restart EMQX**:
   ```bash
   docker compose restart emqx
   ```

3. **Update environment**:
   ```bash
   echo "MQTT_HOST=localhost" >> .env
   ```

## Verification Steps

### Check Service Health

```bash
# All services running
docker compose ps

# Check specific service logs
docker compose logs postgres
docker compose logs ingestor
docker compose logs grafana
```

### Test Data Pipeline

```bash
# Send test message
docker run --rm --network apms-studio-lite_default \
  efrecon/mqtt-client pub -h emqx -t apms/v1/plantA/edge01/system \
  -m '{"ts":"2025-09-04T10:00:00Z","site_id":"plantA","edge_id":"edge01","source":"system","metrics":[{"name":"cpu_usage_pct","value":65.5,"unit":"%"}]}'

# Check data ingestion
docker compose logs ingestor --tail=5

# Verify database
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT COUNT(*) FROM metrics_raw;"
```

### Test Dashboard

```bash
# Check Grafana health
curl -f http://localhost:3300/api/health

# Test database connection from Grafana
docker exec ls_grafana curl -f http://postgres:5432/
```

## Troubleshooting Setup Issues

### Services Won't Start

```bash
# Check service logs
docker compose logs <service_name>

# Restart specific service
docker compose restart <service_name>

# Clean restart
docker compose down -v
docker compose up --build -d
```

### Port Conflicts

```bash
# Check what's using ports
lsof -i :3300
lsof -i :18085

# Stop conflicting services or change ports in docker-compose.yml
```

### Permission Issues

```bash
# Fix script permissions
chmod +x *.sh
chmod +x tools/*.py

# Add user to docker group (Linux)
sudo usermod -aG docker $USER
newgrp docker
```

## Next Steps

After successful setup:
- [Data Generation Guide](data-generation.md)
- [Database Seeding](database-seeding.md)
- [Services Overview](services-overview.md)
- [Troubleshooting](troubleshooting.md)

## Quick Reference

### Essential Commands
```bash
# Start all services
docker compose up --build -d

# Check status
docker compose ps

# View logs
docker compose logs -f

# Stop all services
docker compose down

# Clean restart
docker compose down -v && docker compose up --build -d
```

### Service URLs
- **Grafana**: http://localhost:3300 (admin/admin)
- **EMQX**: http://localhost:18085 (admin/public)
- **API**: http://localhost:8000

### File Structure After Setup
```
apms-studio-lite/
├── docker-compose.yml
├── .env
├── docs/
├── app/
├── ingestor/
├── grafana/
├── tools/
├── scripts/
└── README.md
```
