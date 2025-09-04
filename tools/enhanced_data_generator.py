#!/usr/bin/env python3
"""
Enhanced Data Generator for APMS AI Operations Dashboard
Generates realistic sample data for all enhanced tables
"""

import json
import time
import random
import os
from datetime import datetime, timezone, timedelta
import paho.mqtt.client as mqtt
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configurable via environment
MQTT_HOST = os.getenv("MQTT_HOST", "emqx")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
BASE_TOPIC = "apms/v1/plantA/M001"

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"Connected to MQTT broker at {MQTT_HOST}:{MQTT_PORT}")
    else:
        print(f"Failed to connect to MQTT broker: {rc}")

def on_disconnect(client, userdata, rc):
    print("Disconnected from MQTT broker")

client = mqtt.Client()
client.on_connect = on_connect
client.on_disconnect = on_disconnect

try:
    client.connect(MQTT_HOST, MQTT_PORT, 60)
    client.loop_start()
    time.sleep(1)  # Give time for connection
except Exception as e:
    print(f"Warning: Could not connect to MQTT broker: {e}")
    exit(1)

def now_iso(offset_minutes=0):
    """Get ISO timestamp with optional offset"""
    dt = datetime.now(timezone.utc) + timedelta(minutes=offset_minutes)
    return dt.isoformat()

def generate_historical_data(hours_back=24):
    """Generate historical data for the past N hours"""
    print(f"Generating historical data for the past {hours_back} hours...")

    # Generate data every 5 minutes for the past 24 hours
    total_intervals = (hours_back * 60) // 5

    for i in range(total_intervals):
        offset_minutes = -(total_intervals - i) * 5

        # Generate system metrics
        publish_system_metrics(offset_minutes)

        # Generate production data (less frequent)
        if i % 6 == 0:  # Every 30 minutes
            publish_production_rates(offset_minutes)

        # Generate inference data
        if i % 3 == 0:  # Every 15 minutes
            publish_inference_reports(offset_minutes)

        # Generate camera status
        if i % 12 == 0:  # Every hour
            publish_camera_status(offset_minutes)

        # Generate logs occasionally
        if random.random() < 0.1:  # 10% chance
            publish_machine_logs(offset_minutes)

        # Generate alerts rarely
        if random.random() < 0.05:  # 5% chance
            publish_system_alerts(offset_minutes)

        # Generate downtime events very rarely
        if random.random() < 0.02:  # 2% chance
            publish_downtime_events(offset_minutes)

        time.sleep(0.01)  # Small delay to avoid overwhelming

def publish_system_metrics(offset=0):
    """Publish system metrics with historical timestamp"""
    payload = {
        "ts": now_iso(offset),
        "site_id": "plantA",
        "edge_id": "edge01",
        "source": "system",
        "metrics": [
            {"name": "cpu_usage_pct", "value": round(random.uniform(20, 85), 2), "unit": "%"},
            {"name": "memory_free_gb", "value": round(random.uniform(2, 12), 2), "unit": "GB"},
            {"name": "disk_write_mb_s", "value": round(random.uniform(10, 150), 2), "unit": "MB/s"},
            {"name": "disk_read_mb_s", "value": round(random.uniform(10, 150), 2), "unit": "MB/s"}
        ]
    }
    client.publish(f"{BASE_TOPIC}/system", json.dumps(payload), qos=1)

def publish_production_rates(offset=0):
    """Publish production rates with historical data"""
    machines = ["Seguin", "Dallas", "Houston", "Austin", "SanAntonio", "FortWorth"]
    machine = random.choice(machines)

    # Add some realistic variation
    base_rate = random.uniform(85, 98)
    efficiency = base_rate + random.uniform(-5, 5)

    payload = {
        "ts": now_iso(offset),
        "site_id": "plantA",
        "edge_id": "edge01",
        "machine_id": machine,
        "production_rate": round(base_rate, 2),
        "efficiency_pct": round(max(80, min(100, efficiency)), 2),
        "target_rate": 100.0,
        "actual_rate": round(base_rate * random.uniform(0.95, 1.05), 2),
        "downtime_minutes": random.randint(0, 60) if random.random() < 0.3 else 0
    }
    client.publish(f"{BASE_TOPIC}/production", json.dumps(payload), qos=1)

def publish_inference_reports(offset=0):
    """Publish AI inference reports"""
    models = ["YOLOv5", "Mask R-CNN", "Faster R-CNN", "FaceNet", "Custom CNN", "EfficientDet"]
    types = ["object_detection", "defect_detection", "hazard_detection", "facial_recognition", "safety_compliance", "quality_control"]
    severities = ["Critical", "High", "Medium", "Low"]

    payload = {
        "ts": now_iso(offset),
        "site_id": "plantA",
        "edge_id": "edge01",
        "model_name": random.choice(models),
        "inference_type": random.choice(types),
        "severity": random.choice(severities),
        "confidence": round(random.uniform(0.6, 0.99), 3),
        "details": {
            "bounding_box": [
                random.randint(0, 1920),
                random.randint(0, 1080),
                random.randint(50, 300),
                random.randint(50, 300)
            ],
            "class_id": random.randint(1, 20),
            "class_name": f"class_{random.randint(1, 20)}",
            "processing_time_ms": random.randint(50, 200)
        }
    }
    client.publish(f"{BASE_TOPIC}/inference", json.dumps(payload), qos=1)

def publish_camera_status(offset=0):
    """Publish camera status updates"""
    statuses = ["online", "offline", "maintenance"]
    resolutions = ["1920x1080", "1280x720", "640x480"]

    # Bias towards online status
    status = random.choices(statuses, weights=[0.85, 0.1, 0.05])[0]

    payload = {
        "ts": now_iso(offset),
        "site_id": "plantA",
        "edge_id": "edge01",
        "camera_id": f"cam_{random.randint(1, 20)}",
        "status": status,
        "fps": round(random.uniform(20, 30), 2) if status == "online" else None,
        "resolution": random.choice(resolutions) if status == "online" else None
    }
    client.publish(f"{BASE_TOPIC}/camera", json.dumps(payload), qos=1)

def publish_machine_logs(offset=0):
    """Publish machine logs"""
    log_levels = ["INFO", "WARNING", "ERROR", "CRITICAL"]
    components = ["vision_system", "plc", "edge_device", "camera_feed", "ai_processor", "network"]
    messages = [
        "Vision system initialized successfully",
        "PLC communication timeout detected",
        "Camera feed quality optimized",
        "AI model loaded: processing pipeline ready",
        "Memory usage within normal parameters",
        "Network latency spike detected",
        "Inference processing completed",
        "System health check passed",
        "Calibration routine completed",
        "Backup process initiated"
    ]

    payload = {
        "ts": now_iso(offset),
        "site_id": "plantA",
        "edge_id": "edge01",
        "machine_id": f"machine_{random.randint(1,6)}",
        "log_level": random.choice(log_levels),
        "message": random.choice(messages),
        "component": random.choice(components),
        "details": {
            "process_id": random.randint(1000, 9999),
            "thread_id": random.randint(1, 16),
            "memory_mb": random.randint(100, 2000)
        }
    }
    client.publish(f"{BASE_TOPIC}/logs", json.dumps(payload), qos=1)

def publish_system_alerts(offset=0):
    """Publish system alerts"""
    alert_types = ["cpu_high", "memory_low", "disk_io", "inference_failure", "network_issue", "camera_offline"]
    severities = ["info", "warning", "error", "critical"]
    messages = [
        "CPU usage above 80% threshold",
        "Memory usage below 20% available",
        "Disk I/O performance degraded",
        "AI inference model failed to load",
        "Network connectivity issues detected",
        "Camera feed lost - attempting reconnection",
        "System temperature elevated",
        "Database connection pool exhausted"
    ]

    payload = {
        "ts": now_iso(offset),
        "site_id": "plantA",
        "edge_id": "edge01",
        "alert_type": random.choice(alert_types),
        "severity": random.choice(severities),
        "message": random.choice(messages),
        "acknowledged": random.random() < 0.7  # 70% acknowledged
    }
    client.publish(f"{BASE_TOPIC}/alerts", json.dumps(payload), qos=1)

def publish_downtime_events(offset=0):
    """Publish downtime events"""
    categories = ["maintenance", "failure", "operator_error", "power_outage", "material_shortage", "calibration"]
    severities = ["minor", "major", "critical"]
    reasons = [
        "Scheduled maintenance window",
        "Equipment failure - motor malfunction",
        "Operator training in progress",
        "Power supply interruption",
        "Raw material feed issue",
        "Quality calibration required",
        "Software update deployment",
        "Network configuration change"
    ]

    # Random duration between 15 minutes to 4 hours
    duration_minutes = random.randint(15, 240)
    resolved = random.random() < 0.8  # 80% resolved

    payload = {
        "ts_start": now_iso(offset),
        "ts_end": now_iso(offset + duration_minutes) if resolved else None,
        "site_id": "plantA",
        "edge_id": "edge01",
        "machine_id": f"machine_{random.randint(1,6)}",
        "reason_category": random.choice(categories),
        "reason_details": random.choice(reasons),
        "severity": random.choice(severities),
        "resolved": resolved
    }
    client.publish(f"{BASE_TOPIC}/downtime", json.dumps(payload), qos=1)

if __name__ == "__main__":
    print("🚀 Starting Enhanced APMS Data Generator")
    print("This will generate historical data for the AI Operations Dashboard")
    print("Press Ctrl+C to stop...")

    try:
        # Generate historical data first
        generate_historical_data(hours_back=24)

        print("✅ Historical data generation complete!")
        print("📊 Dashboard should now show rich data visualizations")
        print("🔄 Starting real-time data generation...")

        # Then continue with real-time generation
        while True:
            # Mix of different data types
            functions = [
                publish_system_metrics,
                publish_production_rates,
                publish_inference_reports,
                publish_camera_status,
                publish_machine_logs,
                publish_system_alerts,
                publish_downtime_events
            ]

            # Weight the functions (more system metrics, less alerts)
            weights = [0.4, 0.2, 0.15, 0.1, 0.08, 0.05, 0.02]
            func = random.choices(functions, weights=weights)[0]
            func()

            time.sleep(random.uniform(1, 5))  # 1-5 second intervals

    except KeyboardInterrupt:
        print("\n🛑 Data generation stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        client.disconnect()
        print("🔌 Disconnected from MQTT broker")
