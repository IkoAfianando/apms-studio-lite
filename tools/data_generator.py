#!/usr/bin/env python3
"""
APMS Sample Data Generator
Generates diverse manufacturing metrics for demonstration purposes
Enhanced with basic anomaly simulation capabilities
"""

import json
import time
import random
import os
import sys
from datetime import datetime, timezone
import paho.mqtt.client as mqtt
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configurable via environment
MQTT_HOST = os.getenv("MQTT_HOST", "localhost")  # Use localhost for host machine access
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC_BASE = os.getenv("MQTT_TOPIC", "apms/v1/+/+/+")

# Anomaly simulation settings
ENABLE_ANOMALIES = os.getenv("ENABLE_ANOMALIES", "false").lower() == "true"
ANOMALY_PROBABILITY = float(os.getenv("ANOMALY_PROBABILITY", "0.05"))  # 5% chance per cycle
ANOMALY_DURATION = int(os.getenv("ANOMALY_DURATION", "30"))  # 30 seconds

# Global anomaly state
active_anomalies = {}  # edge_id -> anomaly_info

def trigger_anomaly(edge_id, anomaly_type="random"):
    """Trigger an anomaly for a specific edge/machine"""
    if anomaly_type == "random":
        anomaly_types = ["overheat", "vibration", "power_spike", "efficiency_drop", "downtime"]
        anomaly_type = random.choice(anomaly_types)

    active_anomalies[edge_id] = {
        "type": anomaly_type,
        "start_time": time.time(),
        "duration": ANOMALY_DURATION
    }
    print(f"🔥 Anomaly triggered: {anomaly_type} on {edge_id}")

def update_anomalies():
    """Update and clean up expired anomalies"""
    current_time = time.time()
    expired = []

    for edge_id, anomaly in active_anomalies.items():
        if current_time - anomaly["start_time"] > anomaly["duration"]:
            expired.append(edge_id)

    for edge_id in expired:
        del active_anomalies[edge_id]
        print(f"✅ Anomaly resolved on {edge_id}")

def apply_anomaly_to_metric(edge_id, metric_name, normal_value):
    """Apply anomaly effect to a metric value"""
    if edge_id not in active_anomalies:
        return normal_value

    anomaly = active_anomalies[edge_id]
    anomaly_type = anomaly["type"]

    # Define anomaly effects
    if anomaly_type == "overheat" and metric_name == "temperature_c":
        return round(normal_value * random.uniform(1.5, 2.5), 2)
    elif anomaly_type == "vibration" and metric_name == "vibration_mm_s":
        return round(normal_value * random.uniform(3.0, 8.0), 2)
    elif anomaly_type == "power_spike" and metric_name == "power_consumption_kw":
        return round(normal_value * random.uniform(1.8, 3.0), 2)
    elif anomaly_type == "efficiency_drop" and metric_name == "efficiency_pct":
        return round(normal_value * random.uniform(0.3, 0.7), 2)
    elif anomaly_type == "downtime" and metric_name == "downtime_s":
        return normal_value + random.randint(300, 900)  # Add 5-15 minutes downtime

    return normal_value

def generate_machine_metrics(edge_id, timestamp):
    """Generate realistic machine metrics with anomaly support"""
    base_metrics = [
        {"name": "cycle_time_s", "value": round(random.uniform(45, 180), 2), "unit": "s"},
        {"name": "temperature_c", "value": round(random.uniform(20, 85), 2), "unit": "°C"},
        {"name": "vibration_mm_s", "value": round(random.uniform(0.1, 5.0), 2), "unit": "mm/s"},
        {"name": "power_consumption_kw", "value": round(random.uniform(2.5, 15.0), 2), "unit": "kW"},
        {"name": "efficiency_pct", "value": round(random.uniform(75, 98), 2), "unit": "%"},
        {"name": "parts_produced", "value": random.randint(1, 50), "unit": "count"},
        {"name": "downtime_s", "value": random.randint(0, 300), "unit": "s"},
        {"name": "quality_score", "value": round(random.uniform(85, 100), 2), "unit": "%"}
    ]

    # Apply anomaly effects if enabled
    if ENABLE_ANOMALIES:
        for metric in base_metrics:
            metric["value"] = apply_anomaly_to_metric(edge_id, metric["name"], metric["value"])

    return base_metrics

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
    """Main data generation loop with anomaly simulation"""
    client = mqtt.Client()  # Use default MQTT version
    client.connect(MQTT_HOST, MQTT_PORT, 60)

    sites = ["plantA", "plantB", "plantC"]
    edges = ["edge01", "edge02", "edge03", "edge04"]
    sources = ["machine", "system", "quality"]

    print("🚀 APMS Sample Data Generator Started")
    print(f"📡 Connected to MQTT broker at {MQTT_HOST}:{MQTT_PORT}")
    if ENABLE_ANOMALIES:
        print(f"� Anomaly simulation enabled (probability: {ANOMALY_PROBABILITY*100}%)")
    else:
        print("�📊 Normal operation mode")
    print("📊 Generating diverse manufacturing metrics...")

    message_count = 0

    try:
        while True:
            # Update anomaly states
            if ENABLE_ANOMALIES:
                update_anomalies()

                # Randomly trigger anomalies
                if random.random() < ANOMALY_PROBABILITY:
                    edge_id = random.choice(edges)
                    trigger_anomaly(edge_id)

            # Generate data for multiple sites, edges, and sources
            for site in sites:
                for edge in edges:
                    for source in sources:
                        timestamp = datetime.now(timezone.utc).isoformat()

                        payload = create_sample_payload(site, edge, source, timestamp)
                        topic = f"apms/v1/{site}/{edge}/{source}"

                        client.publish(topic, json.dumps(payload), qos=1)
                        message_count += 1

                        # Show anomaly status
                        anomaly_indicator = ""
                        if ENABLE_ANOMALIES and edge in active_anomalies:
                            anomaly_indicator = f" | � {active_anomalies[edge]['type']}"

                        print(f"📤 {message_count} | {site}/{edge}/{source} | {len(payload['metrics'])} metrics{anomaly_indicator}")

            # Wait before next batch
            active_count = len(active_anomalies) if ENABLE_ANOMALIES else 0
            print(f"⏳ Waiting 10 seconds... (Active anomalies: {active_count})")
            time.sleep(10)

    except KeyboardInterrupt:
        print(f"\n🛑 Generator stopped. Total messages sent: {message_count}")
        if ENABLE_ANOMALIES:
            print(f"🔥 Anomalies simulated: {len(active_anomalies)} active")
        client.disconnect()

if __name__ == "__main__":
    main()
