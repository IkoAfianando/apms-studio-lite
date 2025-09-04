# 💻 Development

Local development setup and contribution guidelines for APMS Studio Lite.

## Local Development Setup

### Prerequisites

Ensure you have all [prerequisites](prerequisites.md) installed.

### Development Environment Setup

```bash
# 1. Clone repository
git clone https://github.com/IkoAfianando/apms-studio-lite
cd apms-studio-lite

# 2. Create Python virtual environment
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# 3. Install Python dependencies
pip install -r requirements.txt
pip install -r ingestor/requirements.txt

# 4. Setup environment
cp .env.example .env
# Edit .env with local settings

# 5. Start infrastructure services
docker compose up -d postgres emqx

# 6. Run ingestor locally
cd ingestor
python app.py
```

### Development Workflow

```bash
# 1. Create feature branch
git checkout -b feature/your-feature-name

# 2. Make changes
# Edit code...

# 3. Test changes
pytest tests/

# 4. Format code
black .
flake8 .

# 5. Commit changes
git add .
git commit -m "Add your feature"

# 6. Push branch
git push origin feature/your-feature-name

# 7. Create pull request
```

## Project Structure

```
apms-studio-lite/
├── docs/                    # Documentation
├── app/                     # FastAPI application
│   ├── main.py             # Main application
│   ├── config.py           # Configuration
│   ├── database.py         # Database connections
│   └── api/                # API routers
│       └── routers/
│           ├── ai.py
│           ├── cameras.py
│           ├── dashboards.py
│           ├── etl.py
│           ├── events.py
│           ├── incidents.py
│           ├── ingest.py
│           └── machines.py
├── ingestor/               # MQTT ingestor service
│   ├── app.py
│   ├── config.py
│   ├── database.py
│   ├── mqtt_client.py
│   └── requirements.txt
├── grafana/                # Grafana configuration
│   ├── dashboards/
│   └── provisioning/
├── tools/                  # Development tools
│   ├── data_generator.py
│   ├── enhanced_data_generator.py
│   ├── custom_data_generator.py
│   ├── publisher.py
│   └── seeder.py
├── scripts/                # Database scripts
│   └── seed_sample_data.py
├── tests/                  # Test suite
│   └── test_app.py
├── docker-compose.yml      # Docker services
├── Dockerfile             # Container definitions
├── requirements.txt       # Python dependencies
└── README.md             # Main documentation
```

## Development Tools

### Data Generators

#### Enhanced Data Generator

**Location**: `tools/enhanced_data_generator.py`

**Purpose**: Generate comprehensive test data including system metrics, production data, and AI inference results.

**Usage**:
```bash
cd tools
python enhanced_data_generator.py
```

**Features**:
- Multi-site simulation (plantA, plantB, plantC)
- Complete metrics coverage
- Realistic data patterns
- Continuous generation

#### Standard Data Generator

**Location**: `tools/data_generator.py`

**Purpose**: Generate focused manufacturing metrics for dashboard testing.

**Usage**:
```bash
cd tools
python data_generator.py
```

**Features**:
- Machine metrics (cycle time, temperature, vibration)
- System metrics (CPU, memory, disk)
- Quality metrics (defect rates, accuracy)

#### Custom Data Generator

**Location**: `tools/custom_data_generator.py`

**Purpose**: Generate machine-only metrics for basic testing.

**Usage**:
```bash
cd tools
python custom_data_generator.py
```

#### Manual Publisher

**Location**: `tools/publisher.py`

**Purpose**: Manually publish MQTT messages for testing.

**Usage**:
```bash
cd tools
python publisher.py
```

### Database Tools

#### Sample Data Seeder

**Location**: `scripts/seed_sample_data.py`

**Purpose**: Populate database with initial manufacturing data.

**Usage**:
```bash
cd scripts
python seed_sample_data.py
```

#### Database Seeder

**Location**: `tools/seeder.py`

**Purpose**: Generate test data for development.

**Usage**:
```bash
cd tools
python seeder.py
```

## Testing

### Running Tests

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

### Test Structure

```
tests/
├── __init__.py
├── test_app.py           # Main application tests
├── test_database.py      # Database tests
├── test_mqtt.py          # MQTT client tests
├── test_api.py           # API endpoint tests
├── fixtures/             # Test fixtures
│   ├── sample_data.json
│   └── test_database.sql
└── conftest.py           # Test configuration
```

### Writing Tests

```python
# test_example.py
import pytest
from app.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

def test_create_machine():
    machine_data = {
        "id": "M001",
        "name": "Test Machine",
        "type": "assembly"
    }
    response = client.post("/machines", json=machine_data)
    assert response.status_code == 201
    assert response.json()["id"] == "M001"
```

## Code Quality

### Code Formatting

```bash
# Format Python code
black .

# Check formatting
black --check .

# Sort imports
isort .
```

### Linting

```bash
# Lint Python code
flake8 .

# Type checking
mypy .

# Security check
bandit -r .
```

### Pre-commit Hooks

```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install

# Run on all files
pre-commit run --all-files
```

### Code Quality Tools

#### Black (Code Formatter)

```python
# pyproject.toml
[tool.black]
line-length = 88
target-version = ['py38', 'py39', 'py310', 'py311']
include = '\.pyi?$'
extend-exclude = '''
/(
  # directories
  \.eggs
  | \.git
  | \.hg
  | \.mypy_cache
  | \.tox
  | \.venv
  | build
  | dist
)/
'''
```

#### Flake8 (Linter)

```ini
# .flake8
[flake8]
max-line-length = 88
extend-ignore = E203, W503
exclude =
    .git,
    __pycache__,
    build,
    dist,
    .venv
```

#### MyPy (Type Checker)

```ini
# mypy.ini
[mypy]
python_version = 3.8
warn_return_any = True
warn_unused_configs = True
disallow_untyped_defs = True
disallow_incomplete_defs = True
check_untyped_defs = True
disallow_untyped_decorators = True
no_implicit_optional = True
warn_redundant_casts = True
warn_unused_ignores = True
warn_no_return = True
warn_unreachable = True
strict_equality = True
```

## API Development

### FastAPI Application Structure

```python
# app/main.py
from fastapi import FastAPI
from app.api.routers import machines, events, incidents

app = FastAPI(
    title="APMS API",
    description="APMS Studio Lite API",
    version="1.0.0"
)

app.include_router(machines.router, prefix="/machines", tags=["machines"])
app.include_router(events.router, prefix="/events", tags=["events"])
app.include_router(incidents.router, prefix="/incidents", tags=["incidents"])

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

### API Router Structure

```python
# app/api/routers/machines.py
from fastapi import APIRouter, HTTPException
from typing import List
from app.schemas.machine import Machine, MachineCreate
from app.services.machine_service import MachineService

router = APIRouter()
service = MachineService()

@router.get("/", response_model=List[Machine])
async def get_machines():
    return await service.get_all()

@router.post("/", response_model=Machine)
async def create_machine(machine: MachineCreate):
    return await service.create(machine)

@router.get("/{machine_id}", response_model=Machine)
async def get_machine(machine_id: str):
    machine = await service.get_by_id(machine_id)
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    return machine
```

### Pydantic Models

```python
# app/schemas/machine.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class MachineBase(BaseModel):
    name: str
    type: str
    status: str = "active"

class MachineCreate(MachineBase):
    id: str
    site_id: str

class Machine(MachineBase):
    id: str
    site_id: str
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        orm_mode = True
```

## Database Development

### SQLAlchemy Models

```python
# app/models/machine.py
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class Machine(Base):
    __tablename__ = "machine"

    id = Column(String, primary_key=True)
    site_id = Column(String, ForeignKey("site.id"))
    name = Column(String, nullable=False)
    type = Column(String)
    status = Column(String, default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
```

### Database Service Layer

```python
# app/services/machine_service.py
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.machine import Machine
from app.schemas.machine import MachineCreate, MachineUpdate

class MachineService:
    def __init__(self, db: Session):
        self.db = db

    async def get_all(self) -> List[Machine]:
        return self.db.query(Machine).all()

    async def get_by_id(self, machine_id: str) -> Optional[Machine]:
        return self.db.query(Machine).filter(Machine.id == machine_id).first()

    async def create(self, machine: MachineCreate) -> Machine:
        db_machine = Machine(**machine.dict())
        self.db.add(db_machine)
        self.db.commit()
        self.db.refresh(db_machine)
        return db_machine

    async def update(self, machine_id: str, machine: MachineUpdate) -> Optional[Machine]:
        db_machine = self.db.query(Machine).filter(Machine.id == machine_id).first()
        if db_machine:
            for key, value in machine.dict(exclude_unset=True).items():
                setattr(db_machine, key, value)
            self.db.commit()
            self.db.refresh(db_machine)
        return db_machine

    async def delete(self, machine_id: str) -> bool:
        db_machine = self.db.query(Machine).filter(Machine.id == machine_id).first()
        if db_machine:
            self.db.delete(db_machine)
            self.db.commit()
            return True
        return False
```

## MQTT Development

### MQTT Client Implementation

```python
# ingestor/mqtt_client.py
import paho.mqtt.client as mqtt
import json
import logging
from typing import Callable

logger = logging.getLogger(__name__)

class MQTTClient:
    def __init__(self, host: str, port: int, topic: str):
        self.host = host
        self.port = port
        self.topic = topic
        self.client = mqtt.Client()
        self.message_callback: Optional[Callable] = None

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            logger.info("Connected to MQTT broker")
            client.subscribe(self.topic)
        else:
            logger.error(f"Failed to connect to MQTT broker: {rc}")

    def on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode())
            logger.info(f"Received message on topic {msg.topic}")
            if self.message_callback:
                self.message_callback(payload)
        except Exception as e:
            logger.error(f"Error processing message: {e}")

    def connect(self):
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.connect(self.host, self.port, 60)
        self.client.loop_start()

    def disconnect(self):
        self.client.loop_stop()
        self.client.disconnect()

    def set_message_callback(self, callback: Callable):
        self.message_callback = callback
```

### Message Processing

```python
# ingestor/message_processor.py
import logging
from typing import Dict, Any
from datetime import datetime, timezone
from pydantic import BaseModel, ValidationError

logger = logging.getLogger(__name__)

class MetricData(BaseModel):
    name: str
    value: float
    unit: str

class MQTTMessage(BaseModel):
    ts: str
    site_id: str
    edge_id: str
    source: str
    metrics: List[MetricData]

class MessageProcessor:
    def __init__(self, database):
        self.database = database

    async def process_message(self, payload: Dict[str, Any]):
        try:
            # Validate message structure
            message = MQTTMessage(**payload)

            # Process each metric
            for metric in message.metrics:
                await self.database.insert_metric(
                    ts=datetime.fromisoformat(message.ts.replace('Z', '+00:00')),
                    site_id=message.site_id,
                    edge_id=message.edge_id,
                    source=message.source,
                    name=metric.name,
                    value=metric.value,
                    unit=metric.unit
                )

            logger.info(f"Processed {len(message.metrics)} metrics")

        except ValidationError as e:
            logger.error(f"Message validation error: {e}")
        except Exception as e:
            logger.error(f"Message processing error: {e}")
```

## Docker Development

### Development Docker Compose

```yaml
# docker-compose.dev.yml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_USER: apms
      POSTGRES_PASSWORD: pgpass
      POSTGRES_DB: apms
    ports:
      - "5432:5432"
    volumes:
      - postgres_dev_data:/var/lib/postgresql/data
      - ./sql:/docker-entrypoint-initdb.d

  emqx:
    image: emqx/emqx:5.8
    ports:
      - "18085:18083"
      - "1883:1883"
    volumes:
      - emqx_dev_data:/opt/emqx/data

  # Local development services
  ingestor:
    build:
      context: .
      dockerfile: ingestor/Dockerfile
    environment:
      - MQTT_HOST=emqx
      - DB_HOST=postgres
    depends_on:
      - postgres
      - emqx
    volumes:
      - ./ingestor:/app
      - /app/__pycache__
    command: python -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload

volumes:
  postgres_dev_data:
  emqx_dev_data:
```

### Multi-stage Dockerfile

```dockerfile
# ingestor/Dockerfile
FROM python:3.11-slim as base

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Development stage
FROM base as development
COPY . .
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# Production stage
FROM base as production
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Contributing Guidelines

### Commit Message Format

```bash
# Format: type(scope): description

# Examples:
feat(api): add machine management endpoints
fix(database): resolve connection timeout issue
docs(readme): update installation instructions
style(ingestor): format code with black
refactor(mqtt): simplify message processing logic
test(api): add unit tests for machine service
chore(deps): update python dependencies
```

### Pull Request Process

1. **Fork** the repository
2. **Create** a feature branch from `main`
3. **Make** your changes
4. **Add** tests for new functionality
5. **Ensure** all tests pass
6. **Update** documentation if needed
7. **Format** code with Black
8. **Lint** code with Flake8
9. **Commit** with descriptive messages
10. **Push** your branch
11. **Create** a Pull Request
12. **Wait** for review and approval

### Code Review Checklist

- [ ] Code follows style guidelines
- [ ] Tests are included and passing
- [ ] Documentation is updated
- [ ] No security vulnerabilities
- [ ] Performance considerations addressed
- [ ] Error handling is appropriate
- [ ] Logging is adequate

## Performance Optimization

### Database Optimization

```sql
-- Add indexes for better query performance
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_metrics_ts_name ON metrics_raw (ts DESC, name);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_metrics_site_edge ON metrics_raw (site_id, edge_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_metrics_val_num ON metrics_raw (name, val_num) WHERE val_num IS NOT NULL;

-- Partition large tables
CREATE TABLE metrics_raw_y2025m09 PARTITION OF metrics_raw
    FOR VALUES FROM ('2025-09-01') TO ('2025-10-01');
```

### API Optimization

```python
# Use async database operations
from sqlalchemy.ext.asyncio import AsyncSession

async def get_machines(db: AsyncSession) -> List[Machine]:
    result = await db.execute(select(Machine))
    return result.scalars().all()

# Implement caching
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend

@router.get("/machines/{machine_id}")
@cache(expire=300)  # Cache for 5 minutes
async def get_machine(machine_id: str):
    return await service.get_by_id(machine_id)
```

### MQTT Optimization

```python
# Use QoS 1 for reliable delivery
client.publish(topic, payload, qos=1)

# Implement batch processing
class BatchProcessor:
    def __init__(self, batch_size=100, flush_interval=5):
        self.batch = []
        self.batch_size = batch_size
        self.flush_interval = flush_interval
        self.last_flush = time.time()

    async def add_message(self, message):
        self.batch.append(message)
        if len(self.batch) >= self.batch_size or \
           time.time() - self.last_flush >= self.flush_interval:
            await self.flush()

    async def flush(self):
        if self.batch:
            await self.database.batch_insert(self.batch)
            self.batch.clear()
            self.last_flush = time.time()
```

## Monitoring & Debugging

### Application Logging

```python
# logging.py
import logging
import sys
from pythonjsonlogger import jsonlogger

def setup_logging(level=logging.INFO):
    logger = logging.getLogger()
    logger.setLevel(level)

    # JSON formatter for production
    json_formatter = jsonlogger.JsonFormatter(
        "%(asctime)s %(name)s %(levelname)s %(message)s"
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(json_formatter)
    logger.addHandler(console_handler)

    # File handler
    file_handler = logging.FileHandler("app.log")
    file_handler.setFormatter(json_formatter)
    logger.addHandler(file_handler)

    return logger
```

### Health Checks

```python
# health.py
from fastapi import APIRouter
from app.database import get_db
from app.mqtt_client import mqtt_client

router = APIRouter()

@router.get("/health")
async def health_check():
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {}
    }

    # Check database
    try:
        db = next(get_db())
        db.execute("SELECT 1")
        health_status["services"]["database"] = "healthy"
    except Exception as e:
        health_status["services"]["database"] = f"unhealthy: {str(e)}"
        health_status["status"] = "unhealthy"

    # Check MQTT
    try:
        if mqtt_client and mqtt_client.client.is_connected():
            health_status["services"]["mqtt"] = "healthy"
        else:
            health_status["services"]["mqtt"] = "unhealthy"
            health_status["status"] = "unhealthy"
    except Exception as e:
        health_status["services"]["mqtt"] = f"unhealthy: {str(e)}"
        health_status["status"] = "unhealthy"

    return health_status
```

### Performance Monitoring

```python
# monitoring.py
import time
import psutil
from functools import wraps

def monitor_performance(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss

        try:
            result = await func(*args, **kwargs)
            return result
        finally:
            end_time = time.time()
            end_memory = psutil.Process().memory_info().rss

            execution_time = end_time - start_time
            memory_used = end_memory - start_memory

            logger.info(
                f"Function {func.__name__} executed in {execution_time:.2f}s, "
                f"memory used: {memory_used / 1024 / 1024:.2f}MB"
            )

    return wrapper
```

## Testing Best Practices

### Unit Tests

```python
# tests/test_machine_service.py
import pytest
from unittest.mock import Mock, AsyncMock
from app.services.machine_service import MachineService
from app.schemas.machine import MachineCreate

@pytest.fixture
def mock_db():
    return Mock()

@pytest.fixture
def machine_service(mock_db):
    return MachineService(mock_db)

@pytest.mark.asyncio
async def test_create_machine(machine_service, mock_db):
    # Arrange
    machine_data = MachineCreate(
        id="M001",
        site_id="plantA",
        name="Test Machine",
        type="assembly"
    )

    # Act
    result = await machine_service.create(machine_data)

    # Assert
    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()
    mock_db.refresh.assert_called_once()
    assert result.id == "M001"
```

### Integration Tests

```python
# tests/test_api_integration.py
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db
from tests.fixtures.test_database import override_get_db

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_create_and_get_machine():
    # Create machine
    machine_data = {
        "id": "M001",
        "site_id": "plantA",
        "name": "Test Machine",
        "type": "assembly"
    }

    response = client.post("/machines", json=machine_data)
    assert response.status_code == 201

    # Get machine
    response = client.get("/machines/M001")
    assert response.status_code == 200
    assert response.json()["name"] == "Test Machine"
```

### Load Testing

```python
# tests/test_load.py
import asyncio
import aiohttp
import time

async def test_api_load():
    async with aiohttp.ClientSession() as session:
        start_time = time.time()

        # Create multiple concurrent requests
        tasks = []
        for i in range(100):
            tasks.append(make_request(session, i))

        results = await asyncio.gather(*tasks)

        end_time = time.time()

        # Analyze results
        successful_requests = sum(1 for r in results if r.status == 200)
        total_time = end_time - start_time
        rps = successful_requests / total_time

        print(f"Requests per second: {rps:.2f}")
        print(f"Success rate: {successful_requests/100:.2%}")

async def make_request(session, request_id):
    machine_data = {
        "id": f"M{request_id:03d}",
        "site_id": "plantA",
        "name": f"Test Machine {request_id}",
        "type": "assembly"
    }

    async with session.post("http://localhost:8000/machines", json=machine_data) as response:
        return response
```

## Deployment

### Development Deployment

```bash
# Start development environment
docker compose -f docker-compose.dev.yml up -d

# View logs
docker compose -f docker-compose.dev.yml logs -f ingestor
```

### Production Deployment

```bash
# Build production images
docker compose build

# Deploy to production
docker compose -f docker-compose.prod.yml up -d

# Run database migrations
docker compose exec ingestor alembic upgrade head

# Check deployment
curl http://your-server:8000/health
```

## Next Steps

- [API Reference](api-reference.md) - Complete API documentation
- [Troubleshooting](troubleshooting.md) - Common issues and solutions
- [Contributing Guide](CONTRIBUTING.md) - Detailed contribution guidelines
