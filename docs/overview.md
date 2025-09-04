# 📖 Overview

This simulator replicates the production APMS architecture on your local machine, allowing safe testing of the entire data pipeline before deploying to factory servers.

## Key Features

- ✅ **Complete Data Pipeline**: MQTT → Database → Visualization
- ✅ **Real-time Monitoring**: Live dashboards with auto-refresh
- ✅ **Multi-site Support**: Simulate multiple plants and edge devices
- ✅ **Rich Data Types**: System metrics, production data, alerts, and more
- ✅ **Easy Setup**: Docker-based with one-command deployment
- ✅ **Extensible**: Add custom metrics and dashboards easily

## Architecture

```
[MQTT Publisher] → [EMQX Broker] → [Ingestor Service] → [Postgres DB] → [Grafana Dashboard]
     ↑                    ↑                ↑                     ↑              ↑
   Test Data         Message Broker    Data Processing     Data Storage   Visualization
```

### Components

#### MQTT Publisher (Data Generators)
- **Purpose**: Simulate edge device data publishing
- **Tools**: `tools/data_generator.py`, `tools/enhanced_data_generator.py`
- **Data Types**: System metrics, production rates, AI inference, alerts

#### EMQX Broker
- **Purpose**: Message broker for IoT data ingestion
- **Access**: http://localhost:18085 (admin/public)
- **Features**: MQTT 5.0, WebSocket support, clustering

#### Ingestor Service
- **Purpose**: MQTT message processing and database insertion
- **Features**: Payload validation, error handling, reconnection logic
- **Language**: Python with FastAPI

#### Postgres Database
- **Purpose**: Primary data storage with time-series optimization
- **Schema**: `metrics_raw` table with deduplication constraints
- **Credentials**: User: `apms`, Password: `pgpass`, DB: `apms`

#### Grafana Dashboard
- **Purpose**: Real-time dashboards and analytics
- **Access**: http://localhost:3300 (admin/admin)
- **Features**: Pre-configured APMS dashboard, auto-refresh, custom queries

## Use Cases

### 🎯 Development & Testing
- **Safe Environment**: Test without affecting production systems
- **Rapid Iteration**: Quick deployment and modification
- **Integration Testing**: Validate complete system workflows

### 📊 Manufacturing Analytics
- **Production Monitoring**: Track cycle times, efficiency, and quality
- **Equipment Health**: Monitor CPU, memory, and system performance
- **Quality Control**: Defect rates and inspection results
- **Multi-Site Support**: Centralized view across multiple facilities

### 🚀 Performance Testing
- **Scalability Testing**: Simulate multiple devices and high data volumes
- **Load Testing**: Test system limits with concurrent publishers
- **Data Validation**: Verify data integrity and processing accuracy

## Data Flow

1. **Data Generation**: Edge devices publish MQTT messages
2. **Message Routing**: EMQX routes messages by topic pattern
3. **Data Processing**: Ingestor validates and transforms messages
4. **Data Storage**: Processed data stored in PostgreSQL
5. **Visualization**: Grafana queries database for real-time dashboards

## Supported Data Types

### System Metrics
- CPU usage percentage
- Memory utilization
- Disk I/O performance
- Network latency

### Production Metrics
- Cycle times
- Production rates
- Efficiency percentages
- Quality metrics

### AI/ML Metrics
- Inference results
- Model performance
- Prediction accuracy
- Anomaly detection

### Operational Metrics
- Machine status
- Downtime events
- Maintenance alerts
- System health

## Quick Links

- [Prerequisites](prerequisites.md)
- [Complete Setup Guide](setup-guide.md)
- [Data Generation](data-generation.md)
- [Services Overview](services-overview.md)
