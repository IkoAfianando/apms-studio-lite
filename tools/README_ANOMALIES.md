# APMS Data Generator Enhancements

## Overview

The APMS Studio Lite data generators have been enhanced with comprehensive machine-level anomaly simulation capabilities. This allows for realistic testing of monitoring systems, alerting mechanisms, and incident response workflows.

## Available Generators

### 1. Enhanced Anomaly Generator (`enhanced_anomaly_generator.py`)

**Features:**
- Advanced machine-specific anomaly patterns
- Realistic failure progression simulation
- Multiple anomaly types with configurable severity
- Automatic anomaly lifecycle management

**Anomaly Types:**
- `gradual_overheat` - Temperature increases gradually over time
- `sudden_failure` - Abrupt metric spikes simulating sudden breakdowns
- `pressure_drop` - Gradual performance degradation
- `vibration_spike` - Oscillating vibration patterns

### 2. Basic Data Generator (`data_generator.py`)

**Features:**
- Simple anomaly simulation via environment variables
- Random anomaly triggering
- Basic anomaly types for quick testing

**Anomaly Types:**
- `overheat` - Temperature spikes
- `vibration` - Vibration increases
- `power_spike` - Power consumption spikes
- `efficiency_drop` - Efficiency decreases
- `downtime` - Extended downtime periods

## Usage

### Basic Generator with Anomalies

```bash
# Enable anomaly simulation
ENABLE_ANOMALIES=true python tools/data_generator.py

# Custom settings
ENABLE_ANOMALIES=true \
ANOMALY_PROBABILITY=0.1 \
ANOMALY_DURATION=60 \
python tools/data_generator.py
```

### Enhanced Anomaly Generator

```bash
# Run with default settings
python tools/enhanced_anomaly_generator.py

# Custom MQTT configuration
MQTT_HOST=localhost \
MQTT_PORT=1883 \
python tools/enhanced_anomaly_generator.py
```

### API-Driven Anomaly Testing

```bash
# Run the test script
python tools/test_anomalies.py
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ENABLE_ANOMALIES` | `false` | Enable/disable anomaly simulation |
| `ANOMALY_PROBABILITY` | `0.05` | Probability of triggering random anomalies (0.0-1.0) |
| `ANOMALY_DURATION` | `30` | Anomaly duration in seconds |
| `MQTT_HOST` | `emqx` | MQTT broker hostname |
| `MQTT_PORT` | `1883` | MQTT broker port |

## API Integration

The enhanced system includes API endpoints for programmatic anomaly control:

### Trigger Anomaly
```http
POST /machines/{machine_id}/trigger_anomaly
Content-Type: application/json

{
  "anomaly_type": "overheat",
  "severity": "high",
  "duration_minutes": 10
}
```

### Check Machine Status
```http
GET /machines/{machine_id}/status
```

### Create Maintenance Event
```http
POST /machines/{machine_id}/maintenance_event
Content-Type: application/json

{
  "event_type": "preventive_maintenance",
  "description": "Scheduled maintenance",
  "technician": "John Doe",
  "estimated_duration_hours": 2
}
```

### Simulate Downtime
```http
POST /machines/{machine_id}/simulate_downtime
Content-Type: application/json

{
  "reason": "maintenance",
  "duration_minutes": 30,
  "operator": "System"
}
```

## Grafana Integration

### Machine Deep Dive Dashboard

The new `machine-deep-dive-dashboard.json` provides:

- **Machine Selector**: Dynamic dropdown to choose specific machines
- **Real-time Metrics**: Live charts for all machine parameters
- **Anomaly Indicators**: Visual alerts for abnormal conditions
- **Historical Trends**: Time-series analysis of machine performance
- **Incident Tracking**: Timeline of events and anomalies
- **Maintenance History**: Records of maintenance activities

### Importing the Dashboard

1. Open Grafana (http://localhost:3000)
2. Navigate to Dashboards → Import
3. Upload `grafana/dashboards/machine-deep-dive-dashboard.json`
4. Select your PostgreSQL datasource
5. Click Import

## Testing Scenarios

### 1. Automated Anomaly Testing
```bash
# Start the enhanced generator
python tools/enhanced_anomaly_generator.py

# In another terminal, run API tests
python tools/test_anomalies.py
```

### 2. Manual Anomaly Triggering
```bash
# Start basic generator with anomalies
ENABLE_ANOMALIES=true python tools/data_generator.py

# Trigger specific anomalies via API
curl -X POST http://localhost:8000/machines/edge01/trigger_anomaly \
  -H 'Content-Type: application/json' \
  -d '{"anomaly_type": "overheat", "severity": "high"}'
```

### 3. Grafana Monitoring
- Import the machine deep dive dashboard
- Select a machine experiencing anomalies
- Observe real-time metric changes
- Check alert notifications
- Review incident history

## Monitoring and Logs

### Generator Logs
```
🔥 Started gradual_overheat anomaly for machine edge01 (severity: medium)
📤 123 | plantA/edge01/machine | 8 metrics | 🔥 gradual_overheat
✅ Anomaly completed for machine edge01
```

### API Logs
```
INFO:     127.0.0.1:12345 - "POST /machines/edge01/trigger_anomaly HTTP/1.1" 200 OK
INFO:     Anomaly triggered: overheat on edge01
```

## Troubleshooting

### Common Issues

1. **MQTT Connection Failed**
   - Ensure EMQX broker is running
   - Check network connectivity
   - Verify MQTT_HOST and MQTT_PORT settings

2. **API Endpoints Not Working**
   - Ensure FastAPI server is running on port 8000
   - Check database connectivity
   - Verify machine IDs exist in database

3. **Grafana Dashboard Not Loading**
   - Ensure PostgreSQL datasource is configured
   - Check database table schemas
   - Verify dashboard JSON is valid

### Performance Considerations

- Anomaly simulation adds ~10-15% CPU overhead
- MQTT message volume increases with anomaly frequency
- Database queries may slow down with high anomaly rates
- Consider adjusting ANOMALY_PROBABILITY for production testing

## Next Steps

1. **Advanced Analytics**: Integrate with ML models for predictive maintenance
2. **Custom Anomalies**: Add domain-specific anomaly patterns
3. **Multi-Machine Scenarios**: Simulate cascading failures across machines
4. **Alert Integration**: Connect with external notification systems
5. **Historical Replay**: Add ability to replay historical anomaly patterns

## Support

For issues or questions:
- Check the usage guide: `./tools/generator_usage.sh`
- Review API documentation at http://localhost:8000/docs
- Monitor system logs for detailed error information
