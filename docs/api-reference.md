# 📚 API Reference

Complete API documentation for APMS Studio Lite REST API endpoints.

## Overview

The APMS API provides RESTful endpoints for managing manufacturing data, machines, events, incidents, and system monitoring.

**Base URL**: `http://localhost:8000`

**Authentication**: None (development environment)

**Content Type**: `application/json`

## Health Check

### GET /health

Check API service health status.

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2025-09-04T10:00:00Z",
  "version": "1.0.0"
}
```

## Machines

### GET /machines

Get all machines.

**Response**:
```json
[
  {
    "id": "M001",
    "site_id": "plantA",
    "name": "Assembly Line 1",
    "type": "assembly",
    "status": "active",
    "created_at": "2025-09-04T08:00:00Z",
    "updated_at": "2025-09-04T08:00:00Z"
  }
]
```

### GET /machines/{machine_id}

Get machine by ID.

**Parameters**:
- `machine_id` (path): Machine identifier

**Response**:
```json
{
  "id": "M001",
  "site_id": "plantA",
  "name": "Assembly Line 1",
  "type": "assembly",
  "status": "active",
  "created_at": "2025-09-04T08:00:00Z",
  "updated_at": "2025-09-04T08:00:00Z"
}
```

### POST /machines

Create a new machine.

**Request**:
```json
{
  "id": "M002",
  "site_id": "plantA",
  "name": "Quality Control Station",
  "type": "qc",
  "status": "active"
}
```

**Response**: Same as GET /machines/{machine_id}

### PUT /machines/{machine_id}

Update machine information.

**Parameters**:
- `machine_id` (path): Machine identifier

**Request**:
```json
{
  "name": "Updated Machine Name",
  "status": "maintenance"
}
```

### DELETE /machines/{machine_id}

Delete a machine.

**Parameters**:
- `machine_id` (path): Machine identifier

**Response**:
```json
{
  "message": "Machine deleted successfully"
}
```

## Events

### GET /events

Get manufacturing events.

**Query Parameters**:
- `machine_id` (optional): Filter by machine
- `event_type` (optional): Filter by event type
- `start_date` (optional): Start date (ISO format)
- `end_date` (optional): End date (ISO format)
- `limit` (optional): Maximum number of results (default: 100)

**Response**:
```json
[
  {
    "id": "E001",
    "machine_id": "M001",
    "event_type": "production_start",
    "ts": "2025-09-04T08:00:00Z",
    "details": {
      "batch_id": "BATCH_001",
      "operator": "John Doe"
    }
  }
]
```

### GET /events/{event_id}

Get event by ID.

**Parameters**:
- `event_id` (path): Event identifier

### POST /events

Create a new event.

**Request**:
```json
{
  "id": "E002",
  "machine_id": "M001",
  "event_type": "production_complete",
  "ts": "2025-09-04T16:00:00Z",
  "details": {
    "units_produced": 150,
    "quality_score": 98.5
  }
}
```

## Incidents

### GET /incidents

Get system incidents.

**Query Parameters**:
- `machine_id` (optional): Filter by machine
- `severity` (optional): Filter by severity (low, medium, high, critical)
- `status` (optional): Filter by status (open, resolved, closed)
- `start_date` (optional): Start date (ISO format)
- `end_date` (optional): End date (ISO format)

**Response**:
```json
[
  {
    "id": "I001",
    "machine_id": "M001",
    "severity": "high",
    "status": "open",
    "ts_created": "2025-09-04T10:30:00Z",
    "ts_resolved": null,
    "description": "Machine breakdown - bearing failure",
    "resolution": null
  }
]
```

### GET /incidents/{incident_id}

Get incident by ID.

**Parameters**:
- `incident_id` (path): Incident identifier

### POST /incidents

Create a new incident.

**Request**:
```json
{
  "id": "I002",
  "machine_id": "M002",
  "severity": "medium",
  "description": "Temperature sensor malfunction",
  "status": "open"
}
```

### PUT /incidents/{incident_id}

Update incident status.

**Parameters**:
- `incident_id` (path): Incident identifier

**Request**:
```json
{
  "status": "resolved",
  "resolution": "Replaced temperature sensor"
}
```

## Metrics

### GET /metrics

Get time-series metrics data.

**Query Parameters**:
- `site_id` (optional): Filter by site
- `edge_id` (optional): Filter by edge device
- `name` (optional): Filter by metric name
- `start_date` (optional): Start date (ISO format)
- `end_date` (optional): End date (ISO format)
- `limit` (optional): Maximum number of results (default: 1000)

**Response**:
```json
[
  {
    "ts": "2025-09-04T10:00:00Z",
    "site_id": "plantA",
    "edge_id": "edge01",
    "source": "machine",
    "name": "cycle_time_s",
    "val_num": 125.5,
    "val_text": null,
    "unit": "s"
  }
]
```

### GET /metrics/summary

Get metrics summary statistics.

**Query Parameters**:
- `site_id` (optional): Filter by site
- `start_date` (optional): Start date (ISO format)
- `end_date` (optional): End date (ISO format)

**Response**:
```json
{
  "total_metrics": 15420,
  "sites": 3,
  "edges": 12,
  "metric_types": 15,
  "date_range": {
    "start": "2025-09-04T00:00:00Z",
    "end": "2025-09-04T23:59:59Z"
  },
  "top_metrics": [
    {
      "name": "cycle_time_s",
      "count": 4320,
      "avg_value": 118.5
    }
  ]
}
```

### POST /metrics

Insert new metrics data (for testing).

**Request**:
```json
{
  "ts": "2025-09-04T10:00:00Z",
  "site_id": "plantA",
  "edge_id": "edge01",
  "source": "machine",
  "metrics": [
    {
      "name": "cycle_time_s",
      "value": 125.5,
      "unit": "s"
    },
    {
      "name": "temperature_c",
      "value": 75.2,
      "unit": "°C"
    }
  ]
}
```

## Sites

### GET /sites

Get all production sites.

**Response**:
```json
[
  {
    "id": "plantA",
    "name": "Plant A - Main Facility",
    "location": "New York, NY",
    "timezone": "America/New_York",
    "created_at": "2025-09-04T08:00:00Z"
  }
]
```

### GET /sites/{site_id}

Get site by ID.

**Parameters**:
- `site_id` (path): Site identifier

### POST /sites

Create a new site.

**Request**:
```json
{
  "id": "plantD",
  "name": "Plant D - New Facility",
  "location": "Seattle, WA",
  "timezone": "America/Los_Angeles"
}
```

### GET /sites/{site_id}/machines

Get all machines at a site.

**Parameters**:
- `site_id` (path): Site identifier

### GET /sites/{site_id}/metrics

Get metrics for a specific site.

**Parameters**:
- `site_id` (path): Site identifier
- `start_date` (optional): Start date (ISO format)
- `end_date` (optional): End date (ISO format)

## Dashboards

### GET /dashboards

Get available dashboards.

**Response**:
```json
[
  {
    "id": "apms-main",
    "name": "APMS Manufacturing Analytics",
    "description": "Main manufacturing dashboard",
    "url": "http://localhost:3300/d/apms-main",
    "panels": 9
  }
]
```

### GET /dashboards/{dashboard_id}

Get dashboard details.

**Parameters**:
- `dashboard_id` (path): Dashboard identifier

### POST /dashboards/{dashboard_id}/refresh

Trigger dashboard refresh.

**Parameters**:
- `dashboard_id` (path): Dashboard identifier

## AI & Inference

### GET /ai/models

Get available AI models.

**Response**:
```json
[
  {
    "id": "quality_predictor_v1",
    "name": "Quality Prediction Model",
    "version": "1.0.0",
    "status": "active",
    "accuracy": 0.95,
    "last_trained": "2025-09-01T00:00:00Z"
  }
]
```

### GET /ai/inference

Get AI inference results.

**Query Parameters**:
- `model_id` (optional): Filter by model
- `start_date` (optional): Start date (ISO format)
- `end_date` (optional): End date (ISO format)

**Response**:
```json
[
  {
    "id": "INF001",
    "model_id": "quality_predictor_v1",
    "ts": "2025-09-04T10:00:00Z",
    "input_data": {
      "cycle_time": 125.5,
      "temperature": 75.2,
      "vibration": 2.1
    },
    "prediction": {
      "quality_score": 0.92,
      "confidence": 0.88
    },
    "actual_result": null
  }
]
```

### POST /ai/inference

Submit data for AI inference.

**Request**:
```json
{
  "model_id": "quality_predictor_v1",
  "data": {
    "cycle_time": 125.5,
    "temperature": 75.2,
    "vibration": 2.1
  }
}
```

## Cameras

### GET /cameras

Get camera devices.

**Response**:
```json
[
  {
    "id": "CAM001",
    "site_id": "plantA",
    "location": "Assembly Line 1",
    "status": "active",
    "resolution": "1920x1080",
    "last_seen": "2025-09-04T10:00:00Z"
  }
]
```

### GET /cameras/{camera_id}

Get camera details.

**Parameters**:
- `camera_id` (path): Camera identifier

### GET /cameras/{camera_id}/status

Get camera status.

**Parameters**:
- `camera_id` (path): Camera identifier

**Response**:
```json
{
  "id": "CAM001",
  "status": "active",
  "last_seen": "2025-09-04T10:00:00Z",
  "uptime": "24h 30m",
  "fps": 30,
  "resolution": "1920x1080"
}
```

## ETL Operations

### GET /etl/jobs

Get ETL job status.

**Response**:
```json
[
  {
    "id": "ETL001",
    "name": "Daily Metrics Aggregation",
    "status": "running",
    "start_time": "2025-09-04T00:00:00Z",
    "progress": 0.75,
    "estimated_completion": "2025-09-04T01:00:00Z"
  }
]
```

### POST /etl/jobs/{job_id}/run

Trigger ETL job execution.

**Parameters**:
- `job_id` (path): ETL job identifier

### GET /etl/logs

Get ETL operation logs.

**Query Parameters**:
- `job_id` (optional): Filter by job
- `start_date` (optional): Start date (ISO format)
- `end_date` (optional): End date (ISO format)
- `level` (optional): Log level (INFO, WARNING, ERROR)

## System

### GET /system/info

Get system information.

**Response**:
```json
{
  "version": "1.0.0",
  "environment": "development",
  "uptime": "2h 30m",
  "database": {
    "status": "healthy",
    "size": "156MB",
    "connections": 5
  },
  "mqtt": {
    "status": "healthy",
    "clients": 3,
    "messages_per_second": 45.2
  }
}
```

### GET /system/metrics

Get system performance metrics.

**Response**:
```json
{
  "cpu_usage": 45.2,
  "memory_usage": 67.8,
  "disk_usage": 23.1,
  "network_rx": 1250000,
  "network_tx": 980000,
  "active_connections": 15
}
```

### GET /system/logs

Get system logs.

**Query Parameters**:
- `level` (optional): Log level (DEBUG, INFO, WARNING, ERROR)
- `service` (optional): Service name
- `start_date` (optional): Start date (ISO format)
- `end_date` (optional): End date (ISO format)
- `limit` (optional): Maximum number of logs (default: 100)

**Response**:
```json
[
  {
    "timestamp": "2025-09-04T10:00:00Z",
    "level": "INFO",
    "service": "ingestor",
    "message": "Processed 50 metrics from plantA/edge01",
    "metadata": {
      "batch_size": 50,
      "processing_time_ms": 125
    }
  }
]
```

## Error Responses

All API endpoints return standard HTTP status codes:

### 400 Bad Request
```json
{
  "error": "Bad Request",
  "message": "Invalid request parameters",
  "details": {
    "field": "machine_id",
    "issue": "Machine ID format is invalid"
  }
}
```

### 401 Unauthorized
```json
{
  "error": "Unauthorized",
  "message": "Authentication required"
}
```

### 403 Forbidden
```json
{
  "error": "Forbidden",
  "message": "Insufficient permissions"
}
```

### 404 Not Found
```json
{
  "error": "Not Found",
  "message": "Resource not found",
  "resource_type": "machine",
  "resource_id": "M999"
}
```

### 409 Conflict
```json
{
  "error": "Conflict",
  "message": "Resource already exists",
  "resource_type": "machine",
  "resource_id": "M001"
}
```

### 422 Unprocessable Entity
```json
{
  "error": "Unprocessable Entity",
  "message": "Validation failed",
  "details": [
    {
      "field": "name",
      "issue": "Field is required"
    },
    {
      "field": "type",
      "issue": "Invalid machine type"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal Server Error",
  "message": "An unexpected error occurred",
  "request_id": "req_123456789"
}
```

## Rate Limiting

API endpoints are rate limited to prevent abuse:

- **General endpoints**: 100 requests per minute per IP
- **Data-intensive endpoints**: 50 requests per minute per IP
- **Write operations**: 20 requests per minute per IP

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1631049600
```

## Pagination

List endpoints support pagination:

**Parameters**:
- `page` (optional): Page number (default: 1)
- `per_page` (optional): Items per page (default: 50, max: 1000)

**Response**:
```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total": 1250,
    "total_pages": 25,
    "has_next": true,
    "has_prev": false
  }
}
```

## Filtering

Most list endpoints support filtering:

**Common Filters**:
- `site_id`: Filter by site
- `machine_id`: Filter by machine
- `start_date`: Filter by start date
- `end_date`: Filter by end date
- `status`: Filter by status
- `type`: Filter by type

**Example**:
```
GET /machines?site_id=plantA&status=active&type=assembly
GET /events?machine_id=M001&start_date=2025-09-01T00:00:00Z&end_date=2025-09-04T23:59:59Z
```

## Sorting

List endpoints support sorting:

**Parameters**:
- `sort_by` (optional): Field to sort by
- `sort_order` (optional): Sort order (asc, desc) (default: asc)

**Example**:
```
GET /machines?sort_by=name&sort_order=asc
GET /events?sort_by=ts&sort_order=desc
```

## Data Formats

### Date/Time Format

All dates use ISO 8601 format with timezone:
```
2025-09-04T10:30:45Z
2025-09-04T10:30:45+05:00
2025-09-04T10:30:45-08:00
```

### Metric Values

Numeric metrics use standard JSON numbers:
```json
{
  "name": "temperature_c",
  "value": 75.5,
  "unit": "°C"
}
```

Text metrics use JSON strings:
```json
{
  "name": "status",
  "value": "normal",
  "unit": "category"
}
```

## WebSocket Support

Real-time updates are available via WebSocket:

**Endpoint**: `ws://localhost:8000/ws`

**Topics**:
- `machines/{machine_id}`: Machine status updates
- `events`: New event notifications
- `incidents`: Incident updates
- `metrics`: Real-time metrics data

**Example**:
```javascript
const ws = new WebSocket('ws://localhost:8000/ws');

ws.onopen = () => {
  ws.send(JSON.stringify({
    action: 'subscribe',
    topic: 'machines/M001'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
};
```

## SDKs and Libraries

### Python Client

```python
import requests

class APMSClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url

    def get_machines(self):
        response = requests.get(f"{self.base_url}/machines")
        return response.json()

    def create_machine(self, machine_data):
        response = requests.post(f"{self.base_url}/machines", json=machine_data)
        return response.json()

# Usage
client = APMSClient()
machines = client.get_machines()
```

### JavaScript Client

```javascript
class APMSClient {
  constructor(baseURL = 'http://localhost:8000') {
    this.baseURL = baseURL;
  }

  async getMachines() {
    const response = await fetch(`${this.baseURL}/machines`);
    return response.json();
  }

  async createMachine(machineData) {
    const response = await fetch(`${this.baseURL}/machines`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(machineData),
    });
    return response.json();
  }
}

// Usage
const client = new APMSClient();
const machines = await client.getMachines();
```

## Versioning

API versioning follows semantic versioning:

- **v1.0.0**: Initial release
- **v1.1.0**: Added AI inference endpoints
- **v1.2.0**: Enhanced filtering and pagination

**Version Header**:
```
Accept: application/vnd.apms.v1+json
```

## Changelog

### v1.0.0
- Initial API release
- Basic CRUD operations for machines, events, incidents
- Metrics data access
- Health check endpoint

### v1.1.0
- Added AI inference endpoints
- Enhanced filtering and search
- WebSocket real-time updates
- Improved error handling

### v1.2.0
- Added camera management
- ETL operations support
- Advanced analytics endpoints
- Rate limiting implementation

## Support

For API support:
- Check the [Troubleshooting](troubleshooting.md) guide
- Review API logs: `docker compose logs api`
- Test with the interactive documentation: http://localhost:8000/docs
- Create an issue on GitHub with API request/response details
