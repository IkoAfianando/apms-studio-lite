#!/usr/bin/env python3
"""
APMS Sample Data Generator
Generates diverse manufacturing metrics for demonstration purposes
"""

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
MQTT_HOST = os.getenv("MQTT_HOST", "emqx")  # Use 'emqx' for Docker network, 'localhost' for local
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC_BASE = os.getenv("MQTT_TOPIC", "apms/v1/+/+/+")

def generate_machine_metrics(edge_id, timestamp):
    """Generate realistic machine metrics"""
    return [
        {"name": "cycle_time_s", "value": round(random.uniform(45, 180), 2), "unit": "s"},
        {"name": "temperature_c", "value": round(random.uniform(20, 85), 2), "unit": "°C"},
        {"name": "vibration_mm_s", "value": round(random.uniform(0.1, 5.0), 2), "unit": "mm/s"},
        {"name": "power_consumption_kw", "value": round(random.uniform(2.5, 15.0), 2), "unit": "kW"},
        {"name": "efficiency_pct", "value": round(random.uniform(75, 98), 2), "unit": "%"},
        {"name": "parts_produced", "value": random.randint(1, 50), "unit": "count"},
        {"name": "downtime_s", "value": random.randint(0, 300), "unit": "s"},
        {"name": "quality_score", "value": round(random.uniform(85, 100), 2), "unit": "%"}
    ]

def generate_system_metrics(edge_id, timestamp):
    """Generate system-level metrics"""
    return [
        {"name": "cpu_usage_pct", "value": round(random.uniform(10, 75), 2), "unit": "%"},
        {"name": "memory_free_gb", "value": round(random.uniform(4, 14), 2), "unit": "GB"},
        {"name": "disk_write_mb_s", "value": round(random.uniform(20, 200), 2), "unit": "MB/s"},
        {"name": "disk_read_mb_s", "value": round(random.uniform(20, 200), 2), "unit": "MB/s"},
        {"name": "network_latency_ms", "value": round(random.uniform(5, 50), 2), "unit": "ms"},
        {"name": "uptime_hours", "value": round(random.uniform(1, 168), 2), "unit": "h"}
    ]

def generate_quality_metrics(edge_id, timestamp):
    """Generate quality control metrics"""
    defect_types = ["none", "dimensional", "surface", "material", "assembly"]
    return [
        {"name": "defect_rate_pct", "value": round(random.uniform(0, 5), 2), "unit": "%"},
        {"name": "inspection_pass_rate", "value": round(random.uniform(92, 99), 2), "unit": "%"},
        {"name": "defect_type", "value": random.choice(defect_types), "unit": "category"},
        {"name": "measurement_accuracy_mm", "value": round(random.uniform(0.01, 0.1), 3), "unit": "mm"}
    ]

def create_sample_payload(site_id, edge_id, source, timestamp):
    """Create a complete sample payload"""
    payload = {
        "ts": timestamp,
        "site_id": site_id,
        "edge_id": edge_id,
        "source": source,
        "metrics": []
    }

    if source == "machine":
        payload["metrics"] = generate_machine_metrics(edge_id, timestamp)
    elif source == "system":
        payload["metrics"] = generate_system_metrics(edge_id, timestamp)
    elif source == "quality":
        payload["metrics"] = generate_quality_metrics(edge_id, timestamp)
    else:
        # Default to system metrics
        payload["metrics"] = generate_system_metrics(edge_id, timestamp)

    return payload

def main():
    """Main data generation loop"""
    client = mqtt.Client()
    client.connect(MQTT_HOST, MQTT_PORT, 60)

    sites = ["plantA", "plantB", "plantC"]
    edges = ["edge01", "edge02", "edge03", "edge04"]
    sources = ["machine", "system", "quality"]

    print("🚀 APMS Sample Data Generator Started")
    print(f"📡 Connected to MQTT broker at {MQTT_HOST}:{MQTT_PORT}")
    print("📊 Generating diverse manufacturing metrics...")

    message_count = 0

    try:
        while True:
            # Generate data for multiple sites, edges, and sources
            for site in sites:
                for edge in edges:
                    for source in sources:
                        timestamp = datetime.now(timezone.utc).isoformat()

                        payload = create_sample_payload(site, edge, source, timestamp)
                        topic = f"apms/v1/{site}/{edge}/{source}"

                        client.publish(topic, json.dumps(payload), qos=1)
                        message_count += 1

                        print(f"📤 Published {message_count} messages | {site}/{edge}/{source} | {len(payload['metrics'])} metrics")

            # Wait before next batch
            print(f"⏳ Waiting 10 seconds before next batch... (Total: {message_count} messages)")
            time.sleep(10)

    except KeyboardInterrupt:
        print(f"\n🛑 Generator stopped. Total messages sent: {message_count}")
        client.disconnect()

if __name__ == "__main__":
    main()
