# ⚙️ Environment Configuration

Configure APMS Studio Lite for different deployment scenarios and development environments.

## .env File Structure

The main configuration file `.env` contains all environment variables:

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

## Configuration Options

### For Local Development

When running data generators from your host machine:

```bash
# Use localhost for MQTT
MQTT_HOST=localhost
MQTT_PORT=1883

# Use local database connection
DATABASE_URL=postgresql://apms:pgpass@localhost:5432/apms

# Enable MQTT port exposure in docker-compose.yml
# ports:
#   - "1883:1883"
```

### For Docker Environment

When all services run in Docker containers:

```bash
# Use service names for inter-container communication
MQTT_HOST=emqx
DATABASE_URL=postgresql://apms:pgpass@postgres:5432/apms

# MQTT port not exposed (internal only)
```

### For Production Deployment

```bash
# Use secure passwords
POSTGRES_PASSWORD=your_secure_password_here

# Configure external database
DATABASE_URL=postgresql://apms:secure_password@your-db-host:5432/apms

# Configure external MQTT broker
MQTT_HOST=your-mqtt-broker.com
MQTT_PORT=8883  # Secure MQTT
```

## Environment Variables Reference

### Database Configuration

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `POSTGRES_PASSWORD` | Database password | `pgpass` | Yes |
| `POSTGRES_USER` | Database username | `apms` | Yes |
| `POSTGRES_DB` | Database name | `apms` | Yes |
| `DATABASE_URL` | Full database connection URL | Auto-generated | No |
| `PG_DSN` | PostgreSQL DSN string | Auto-generated | No |

### MQTT Configuration

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `MQTT_HOST` | MQTT broker hostname | `emqx` | Yes |
| `MQTT_PORT` | MQTT broker port | `1883` | Yes |
| `MQTT_TOPIC` | MQTT topic pattern | `apms/v1/+/+/+` | Yes |

### Service Configuration

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `GRAFANA_ADMIN_PASSWORD` | Grafana admin password | `admin` | No |
| `EMQX_ADMIN_PASSWORD` | EMQX admin password | `public` | No |

## Docker Compose Configuration

### Port Mappings

```yaml
# docker-compose.yml
services:
  emqx:
    ports:
      - "18085:18083"  # EMQX Dashboard
      - "1883:1883"    # MQTT Broker (optional)

  grafana:
    ports:
      - "3300:3000"    # Grafana Dashboard

  postgres:
    ports:
      # - "5432:5432"  # Database (optional, for external access)

  api:
    ports:
      - "8000:8000"    # FastAPI
```

### Volume Mappings

```yaml
# docker-compose.yml
services:
  postgres:
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./sql:/docker-entrypoint-initdb.d

  grafana:
    volumes:
      - grafana_data:/var/lib/grafana
      - ./grafana/provisioning:/etc/grafana/provisioning
      - ./grafana/dashboards:/var/lib/grafana/dashboards

  emqx:
    volumes:
      - emqx_data:/opt/emqx/data
```

## Advanced Configuration

### Custom MQTT Topics

```bash
# Multiple topic patterns
MQTT_TOPIC=apms/v1/+/+/+,factory/+/+/+

# Specific site topics
MQTT_TOPIC=apms/v1/plantA/+/+,apms/v1/plantB/+/+
```

### Database Connection Pooling

```bash
# Connection pool settings
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_POOL_TIMEOUT=30
```

### Logging Configuration

```bash
# Log levels
LOG_LEVEL=INFO
INGESTOR_LOG_LEVEL=DEBUG
API_LOG_LEVEL=WARNING

# Log format
LOG_FORMAT=json
```

## Environment-Specific Configurations

### Development Environment

```bash
# .env.development
MQTT_HOST=localhost
DATABASE_URL=postgresql://apms:pgpass@localhost:5432/apms
LOG_LEVEL=DEBUG
GRAFANA_ADMIN_PASSWORD=dev_admin
```

### Testing Environment

```bash
# .env.testing
MQTT_HOST=emqx
DATABASE_URL=postgresql://apms:pgpass@postgres:5432/apms_test
LOG_LEVEL=INFO
DATA_RETENTION_DAYS=7
```

### Production Environment

```bash
# .env.production
POSTGRES_PASSWORD=secure_production_password
MQTT_HOST=secure-mqtt-broker.company.com
MQTT_PORT=8883
DATABASE_URL=postgresql://apms:secure_password@prod-db.company.com:5432/apms
LOG_LEVEL=WARNING
BACKUP_ENABLED=true
```

## Configuration Validation

### Test Database Connection

```bash
# Test from host
psql "postgresql://apms:pgpass@localhost:5432/apms" -c "SELECT version();"

# Test from container
docker exec ls_postgres psql -U apms -d apms -c "SELECT COUNT(*) FROM metrics_raw;"
```

### Test MQTT Connection

```bash
# Test MQTT connection
docker run --rm --network apms-studio-lite_default \
  efrecon/mqtt-client pub -h emqx -t test/connection \
  -m "Connection test at $(date)"

# Check EMQX logs
docker compose logs emqx --tail=5
```

### Validate Environment Variables

```bash
# Check all environment variables
docker exec ls_ingestor env | grep -E "(MQTT|DATABASE|POSTGRES)"

# Validate .env file syntax
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('Environment loaded successfully')"
```

## Security Considerations

### Password Management

```bash
# Generate secure passwords
openssl rand -base64 32

# Use password managers or secret stores
# Avoid hardcoding passwords in version control
```

### Network Security

```bash
# Use secure MQTT (MQTTS)
MQTT_PORT=8883
MQTT_TLS=true

# Database SSL
DATABASE_URL=postgresql://user:pass@host:5432/db?sslmode=require

# Firewall rules
# Only expose necessary ports
```

### Access Control

```bash
# Grafana authentication
GRAFANA_ADMIN_USER=admin
GRAFANA_ADMIN_PASSWORD=secure_password

# EMQX authentication
EMQX_ADMIN_USER=admin
EMQX_ADMIN_PASSWORD=secure_password
```

## Troubleshooting Configuration

### Environment Variable Issues

```bash
# Check if .env is loaded
docker exec ls_ingestor env | grep MQTT_HOST

# Validate .env file
cat .env | grep -v '^#' | grep -v '^$'

# Reload environment
docker compose down && docker compose up -d
```

### Connection Issues

```bash
# Test database connectivity
docker exec ls_ingestor python -c "
import psycopg2
conn = psycopg2.connect('dbname=apms user=apms password=pgpass host=postgres')
print('Database connection successful')
conn.close()
"

# Test MQTT connectivity
docker exec ls_ingestor python -c "
import paho.mqtt.client as mqtt
client = mqtt.Client()
client.connect('emqx', 1883, 60)
print('MQTT connection successful')
client.disconnect()
"
```

### Service Configuration Issues

```bash
# Check service configurations
docker compose config

# Validate docker-compose.yml syntax
docker compose config --quiet

# View service-specific environment
docker exec ls_ingestor env
```

## Configuration Files

### .env.example

```bash
# Copy this file to .env and customize
cp .env.example .env

# Edit with your settings
nano .env
```

### docker-compose.override.yml

```yaml
# Override docker-compose.yml for custom configuration
version: '3.8'
services:
  grafana:
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=your_secure_password
    ports:
      - "3300:3000"
```

## Best Practices

1. **Never commit .env files** to version control
2. **Use different passwords** for each environment
3. **Document custom configurations** in comments
4. **Test configurations** before deploying
5. **Use environment-specific** configuration files
6. **Monitor configuration changes** with logs
7. **Backup configurations** regularly
8. **Validate configurations** on startup

## Quick Reference

### Essential Environment Variables
```bash
# Required for basic operation
POSTGRES_PASSWORD=pgpass
MQTT_HOST=emqx
DATABASE_URL=postgresql://apms:pgpass@postgres:5432/apms
```

### Common Configuration Commands
```bash
# Edit environment
nano .env

# Reload services
docker compose down && docker compose up -d

# Check configuration
docker compose config

# View service environment
docker exec <service> env
```
