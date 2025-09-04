# 🌱 Database Seeding

Learn how to populate your APMS database with initial data for testing and development.

## Available Seeders

### 1. Sample Data Seeder (`scripts/seed_sample_data.py`)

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

### 2. Tools Seeder (`tools/seeder.py`)

**Purpose**: Generate test data for development and testing.

```bash
cd tools
python seeder.py
```

### 3. Docker Seeder Service

The `seeder` service in docker-compose.yml can be used for automated seeding:

```bash
# Run seeder profile
docker compose --profile seeder up

# Or run manually
docker compose run --rm seeder
```

## Seeding Workflow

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

## Seeding Options

### For Development

```bash
# Quick seeding with minimal data
cd scripts
python seed_sample_data.py --minimal

# Full seeding with comprehensive data
cd scripts
python seed_sample_data.py --full
```

### For Testing

```bash
# Generate test scenarios
cd tools
python seeder.py --scenarios

# Generate edge cases
cd tools
python seeder.py --edge-cases
```

## Sample Data Structure

### Production Sites

```sql
-- Sample sites created by seeder
INSERT INTO site (id, name, location, timezone) VALUES
  ('plantA', 'Plant A - Main Facility', 'New York, NY', 'America/New_York'),
  ('plantB', 'Plant B - Secondary', 'Los Angeles, CA', 'America/Los_Angeles'),
  ('plantC', 'Plant C - Warehouse', 'Chicago, IL', 'America/Chicago');
```

### Machines

```sql
-- Sample machines
INSERT INTO machine (id, site_id, name, type, status) VALUES
  ('M001', 'plantA', 'Assembly Line 1', 'assembly', 'active'),
  ('M002', 'plantA', 'Quality Control', 'qc', 'active'),
  ('M003', 'plantB', 'Packaging Machine', 'packaging', 'maintenance');
```

### Manufacturing Events

```sql
-- Sample production events
INSERT INTO manufacturing_event (id, machine_id, event_type, ts, details) VALUES
  ('E001', 'M001', 'production_start', '2025-09-04T08:00:00Z', '{"batch_id": "BATCH_001"}'),
  ('E002', 'M001', 'production_complete', '2025-09-04T16:00:00Z', '{"units_produced": 150}'),
  ('E003', 'M002', 'quality_check', '2025-09-04T12:00:00Z', '{"defect_rate": 0.02}');
```

### Incidents

```sql
-- Sample incidents
INSERT INTO incident (id, machine_id, severity, status, ts_created, description) VALUES
  ('I001', 'M003', 'high', 'open', '2025-09-04T10:30:00Z', 'Machine breakdown - bearing failure'),
  ('I002', 'M001', 'medium', 'resolved', '2025-09-03T14:15:00Z', 'Power fluctuation detected');
```

## Custom Seeding

### Creating Custom Seed Data

```python
# custom_seeder.py
import psycopg2
from datetime import datetime, timezone

def seed_custom_data():
    conn = psycopg2.connect(
        dbname="apms",
        user="apms",
        password="pgpass",
        host="localhost"
    )

    with conn.cursor() as cur:
        # Insert custom sites
        cur.execute("""
            INSERT INTO site (id, name, location, timezone)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING
        """, ('plantD', 'Plant D - New Facility', 'Seattle, WA', 'America/Los_Angeles'))

        # Insert custom machines
        cur.execute("""
            INSERT INTO machine (id, site_id, name, type, status)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING
        """, ('M100', 'plantD', 'Robotic Arm 1', 'robot', 'active'))

    conn.commit()
    conn.close()

if __name__ == "__main__":
    seed_custom_data()
    print("Custom data seeded successfully!")
```

### Running Custom Seeder

```bash
# Run custom seeder
python custom_seeder.py

# Or run from container
docker cp custom_seeder.py ls_postgres:/tmp/
docker exec -it ls_postgres bash -c "cd /tmp && python custom_seeder.py"
```

## Database Schema Overview

### Core Tables

```sql
-- Sites table
CREATE TABLE site (
    id VARCHAR PRIMARY KEY,
    name VARCHAR NOT NULL,
    location VARCHAR,
    timezone VARCHAR DEFAULT 'UTC'
);

-- Machines table
CREATE TABLE machine (
    id VARCHAR PRIMARY KEY,
    site_id VARCHAR REFERENCES site(id),
    name VARCHAR NOT NULL,
    type VARCHAR,
    status VARCHAR DEFAULT 'active'
);

-- Manufacturing events
CREATE TABLE manufacturing_event (
    id VARCHAR PRIMARY KEY,
    machine_id VARCHAR REFERENCES machine(id),
    event_type VARCHAR NOT NULL,
    ts TIMESTAMPTZ NOT NULL,
    details JSONB
);

-- Incidents table
CREATE TABLE incident (
    id VARCHAR PRIMARY KEY,
    machine_id VARCHAR REFERENCES machine(id),
    severity VARCHAR,
    status VARCHAR DEFAULT 'open',
    ts_created TIMESTAMPTZ DEFAULT NOW(),
    ts_resolved TIMESTAMPTZ,
    description TEXT
);

-- Metrics raw data (from MQTT ingestion)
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
```

## Seeding Best Practices

### Data Consistency

```python
# Use transactions for data consistency
def seed_with_transaction():
    conn = psycopg2.connect(...)
    try:
        with conn:
            with conn.cursor() as cur:
                # All operations in one transaction
                cur.execute("INSERT INTO site ...")
                cur.execute("INSERT INTO machine ...")
                cur.execute("INSERT INTO manufacturing_event ...")
        print("All data seeded successfully!")
    except Exception as e:
        print(f"Seeding failed: {e}")
        conn.rollback()
```

### Handling Conflicts

```python
# Use ON CONFLICT for safe updates
def safe_seed_machine(cur, machine_data):
    cur.execute("""
        INSERT INTO machine (id, site_id, name, type, status)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (id) DO UPDATE SET
            name = EXCLUDED.name,
            type = EXCLUDED.type,
            status = EXCLUDED.status
    """, machine_data)
```

### Batch Processing

```python
# Batch insert for better performance
def batch_seed_machines(cur, machines):
    cur.executemany("""
        INSERT INTO machine (id, site_id, name, type, status)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (id) DO NOTHING
    """, machines)
```

## Verification Queries

### Check Seeded Data

```bash
# Count records in each table
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT
  'sites' as table_name, COUNT(*) as count FROM site
UNION ALL
SELECT 'machines', COUNT(*) FROM machine
UNION ALL
SELECT 'events', COUNT(*) FROM manufacturing_event
UNION ALL
SELECT 'incidents', COUNT(*) FROM incident
UNION ALL
SELECT 'metrics', COUNT(*) FROM metrics_raw;"

# View sample data
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT s.name as site, m.name as machine, m.type, m.status
FROM machine m
JOIN site s ON m.site_id = s.id
ORDER BY s.name, m.name;"

# Check recent events
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT e.event_type, m.name as machine, s.name as site, e.ts
FROM manufacturing_event e
JOIN machine m ON e.machine_id = m.id
JOIN site s ON m.site_id = s.id
ORDER BY e.ts DESC
LIMIT 10;"
```

### Data Quality Checks

```bash
# Check for orphaned records
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT 'Orphaned machines' as issue, COUNT(*) as count
FROM machine m
LEFT JOIN site s ON m.site_id = s.id
WHERE s.id IS NULL;"

# Validate foreign key constraints
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT 'Invalid machine references' as issue, COUNT(*) as count
FROM manufacturing_event e
LEFT JOIN machine m ON e.machine_id = m.id
WHERE m.id IS NULL;"
```

## Automated Seeding

### Docker Compose Profile

```yaml
# docker-compose.yml
services:
  seeder:
    build: ./seeder
    depends_on:
      postgres:
        condition: service_healthy
    profiles:
      - seeder
```

### Automated Seeding Script

```bash
# auto_seed.sh
#!/bin/bash

echo "🌱 Starting automated seeding process..."

# Wait for database to be ready
echo "Waiting for database..."
docker compose exec postgres pg_isready -U apms -d apms

# Run seeders in order
echo "Running sample data seeder..."
cd scripts && python seed_sample_data.py

echo "Running tools seeder..."
cd ../tools && python seeder.py

echo "Running custom seeders..."
# Add custom seeders here

echo "✅ Seeding completed!"
```

## Troubleshooting Seeding

### Database Connection Issues

```bash
# Check database status
docker compose exec postgres pg_isready -U apms -d apms

# Test connection
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT version();"

# Check database logs
docker compose logs postgres --tail=20
```

### Permission Issues

```bash
# Check user permissions
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT rolname, rolsuper, rolcreaterole, rolcreatedb
FROM pg_roles WHERE rolname = 'apms';"

# Grant necessary permissions
docker exec -it ls_postgres psql -U postgres -d apms -c "
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO apms;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO apms;"
```

### Data Validation Errors

```bash
# Check constraint violations
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT
  constraint_name,
  table_name,
  constraint_type
FROM information_schema.table_constraints
WHERE constraint_type = 'FOREIGN KEY';"

# Validate data before insertion
docker exec -it ls_postgres psql -U apms -d apms -c "
SELECT 'Invalid site references' as issue, COUNT(*) as count
FROM machine
WHERE site_id NOT IN (SELECT id FROM site);"
```

## Performance Considerations

### Indexing for Seeded Data

```sql
-- Add indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_machine_site ON machine(site_id);
CREATE INDEX IF NOT EXISTS idx_event_machine ON manufacturing_event(machine_id);
CREATE INDEX IF NOT EXISTS idx_event_ts ON manufacturing_event(ts);
CREATE INDEX IF NOT EXISTS idx_incident_machine ON incident(machine_id);
CREATE INDEX IF NOT EXISTS idx_metrics_ts ON metrics_raw(ts DESC);
```

### Bulk Loading Optimization

```python
# Use COPY for large datasets
def bulk_load_from_csv(cur, csv_file, table_name):
    with open(csv_file, 'r') as f:
        cur.copy_expert(f"COPY {table_name} FROM STDIN WITH CSV HEADER", f)
```

## Backup and Recovery

### Backup Seeded Data

```bash
# Backup database
docker exec ls_postgres pg_dump -U apms -d apms > backup_$(date +%Y%m%d_%H%M%S).sql

# Backup specific tables
docker exec ls_postgres pg_dump -U apms -d apms -t site -t machine > structure_backup.sql
```

### Restore from Backup

```bash
# Restore database
docker exec -i ls_postgres psql -U apms -d apms < backup_file.sql

# Selective restore
docker exec -i ls_postgres psql -U apms -d apms -c "
TRUNCATE machine CASCADE;
" < machine_backup.sql
```

## Quick Reference

### Essential Seeding Commands

```bash
# Run sample seeder
cd scripts && python seed_sample_data.py

# Run tools seeder
cd tools && python seeder.py

# Check seeded data
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT COUNT(*) FROM machine;"

# View seeded sites
docker exec -it ls_postgres psql -U apms -d apms -c "SELECT * FROM site;"
```

### Seeder Files Location

```
scripts/
├── seed_sample_data.py     # Main sample data seeder
└── custom_seeders/         # Custom seeding scripts

tools/
├── seeder.py              # Development test data
└── custom_seeder.py       # Additional test data
```

### Common Seeding Scenarios

1. **Fresh Development Setup**
   ```bash
   docker compose down -v
   docker compose up -d
   sleep 10
   cd scripts && python seed_sample_data.py
   ```

2. **Add New Site**
   ```bash
   docker exec -it ls_postgres psql -U apms -d apms -c "
   INSERT INTO site (id, name, location) VALUES ('plantX', 'New Plant', 'Location');
   "
   ```

3. **Reset and Reseed**
   ```bash
   docker compose exec postgres psql -U apms -d apms -c "
   TRUNCATE manufacturing_event, incident, machine, site CASCADE;
   "
   cd scripts && python seed_sample_data.py
   ```

## Next Steps

- [Services Overview](services-overview.md) - Understand each component
- [Data Generation](data-generation.md) - Generate real-time test data
- [Troubleshooting](troubleshooting.md) - Common issues and solutions
