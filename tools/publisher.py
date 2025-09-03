import json
import time
import random
import os
from datetime import datetime, timezone
import paho.mqtt.client as mqtt
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configurable via environment
MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
BASE_TOPIC = "apms/v1/plantA/edge01"

client = mqtt.Client()
client.connect(MQTT_HOST, MQTT_PORT, 60)

def now_iso():
    return datetime.now(timezone.utc).isoformat()

def publish_system_metrics():
    """Publish system metrics (CPU, Memory, Disk I/O)"""
    payload = {
        "ts": now_iso(),
        "site_id": "plantA",
        "edge_id": "edge01",
        "source": "system",
        "metrics": [
            {"name": "cpu_usage_pct", "value": round(random.uniform(10, 75), 2), "unit": "%"},
            {"name": "memory_free_gb", "value": round(random.uniform(4, 14), 2), "unit": "GB"},
            {"name": "disk_write_mb_s", "value": round(random.uniform(20, 200), 2), "unit": "MB/s"},
            {"name": "disk_read_mb_s", "value": round(random.uniform(20, 200), 2), "unit": "MB/s"}
        ]
    }
    client.publish(f"{BASE_TOPIC}/system", json.dumps(payload), qos=1)
    print("Published system metrics →", payload["ts"])

def publish_machine_logs():
    """Publish machine logs similar to user's sample"""
    log_levels = ["INFO", "WARNING", "ERROR", "CRITICAL"]
    components = ["vision_system", "plc", "edge_device", "camera_feed"]
    messages = [
        "Vision system initialized successfully",
        "PLC communication timeout",
        "Camera feed quality degraded",
        "Inference model loaded: YOLOv5",
        "Memory usage above threshold",
        "Disk I/O performance warning"
    ]

    payload = {
        "ts": now_iso(),
        "site_id": "plantA",
        "edge_id": "edge01",
        "machine_id": f"machine_{random.randint(1,5)}",
        "log_level": random.choice(log_levels),
        "message": random.choice(messages),
        "component": random.choice(components),
        "details": {
            "process_id": random.randint(1000, 9999),
            "thread_id": random.randint(1, 10)
        }
    }
    client.publish(f"{BASE_TOPIC}/logs", json.dumps(payload), qos=1)
    print("Published machine log →", payload["ts"])

def publish_production_rates():
    """Publish production rates similar to user's sample"""
    machines = ["Seguin", "Dallas", "Houston", "Austin", "SanAntonio"]
    machine = random.choice(machines)

    payload = {
        "ts": now_iso(),
        "site_id": "plantA",
        "edge_id": "edge01",
        "machine_id": machine,
        "production_rate": round(random.uniform(85, 95), 2),
        "efficiency_pct": round(random.uniform(88, 98), 2),
        "target_rate": 100.0,
        "actual_rate": round(random.uniform(85, 95), 2),
        "downtime_minutes": random.randint(0, 30)
    }
    client.publish(f"{BASE_TOPIC}/production", json.dumps(payload), qos=1)
    print(f"Published production rate for {machine} →", payload["ts"])

def publish_inference_reports():
    """Publish inference reports similar to user's sample"""
    models = ["YOLOv5", "Mask R-CNN", "Faster R-CNN", "FaceNet", "Custom CNN"]
    types = ["object_detection", "defect_detection", "hazard_detection", "facial_recognition", "safety_compliance"]
    severities = ["Critical", "High", "Medium", "Low"]

    payload = {
        "ts": now_iso(),
        "site_id": "plantA",
        "edge_id": "edge01",
        "model_name": random.choice(models),
        "inference_type": random.choice(types),
        "severity": random.choice(severities),
        "confidence": round(random.uniform(0.7, 0.99), 3),
        "details": {
            "bounding_box": [random.randint(0, 1920), random.randint(0, 1080), random.randint(50, 200), random.randint(50, 200)],
            "class_id": random.randint(1, 10),
            "class_name": f"class_{random.randint(1, 10)}"
        }
    }
    client.publish(f"{BASE_TOPIC}/inference", json.dumps(payload), qos=1)
    print("Published inference report →", payload["ts"])

def publish_camera_status():
    """Publish camera status similar to user's sample"""
    statuses = ["online", "offline", "maintenance"]
    resolutions = ["1920x1080", "1280x720", "640x480"]

    payload = {
        "ts": now_iso(),
        "site_id": "plantA",
        "edge_id": "edge01",
        "camera_id": f"cam_{random.randint(1, 20)}",
        "status": random.choices(statuses, weights=[0.8, 0.15, 0.05])[0],
        "fps": round(random.uniform(25, 30), 2),
        "resolution": random.choice(resolutions)
    }
    client.publish(f"{BASE_TOPIC}/camera", json.dumps(payload), qos=1)
    print("Published camera status →", payload["ts"])

def publish_downtime_events():
    """Publish downtime events for analysis"""
    categories = ["maintenance", "failure", "operator_error", "power_outage", "material_shortage"]
    severities = ["minor", "major", "critical"]

    # Random duration between 5 minutes to 2 hours
    duration_minutes = random.randint(5, 120)
    ts_start = datetime.now(timezone.utc)
    ts_end = ts_start if random.random() < 0.3 else None  # 30% chance of ongoing downtime

    payload = {
        "ts_start": ts_start.isoformat(),
        "ts_end": ts_end.isoformat() if ts_end else None,
        "site_id": "plantA",
        "edge_id": "edge01",
        "machine_id": f"machine_{random.randint(1,5)}",
        "reason_category": random.choice(categories),
        "reason_details": f"Detailed description of {random.choice(categories)} event",
        "severity": random.choice(severities),
        "resolved": ts_end is not None
    }
    client.publish(f"{BASE_TOPIC}/downtime", json.dumps(payload), qos=1)
    print("Published downtime event →", payload["ts_start"])

def publish_system_alerts():
    """Publish system alerts"""
    alert_types = ["cpu_high", "memory_low", "disk_io", "inference_failure", "network_issue"]
    severities = ["info", "warning", "error", "critical"]
    messages = [
        "CPU usage above 80%",
        "Memory usage below 20%",
        "Disk I/O performance degraded",
        "Inference model failed to load",
        "Network connectivity issues detected"
    ]

    payload = {
        "ts": now_iso(),
        "site_id": "plantA",
        "edge_id": "edge01",
        "alert_type": random.choice(alert_types),
        "severity": random.choice(severities),
        "message": random.choice(messages),
        "acknowledged": random.random() < 0.5
    }
    client.publish(f"{BASE_TOPIC}/alerts", json.dumps(payload), qos=1)
    print("Published system alert →", payload["ts"])

# Main publishing loop
publish_functions = [
    publish_system_metrics,
    publish_machine_logs,
    publish_production_rates,
    publish_inference_reports,
    publish_camera_status,
    publish_downtime_events,
    publish_system_alerts
]

while True:
    # Randomly select and publish different types of data
    publish_func = random.choice(publish_functions)
    publish_func()
    time.sleep(random.uniform(2, 8))  # Random interval between 2-8 seconds
