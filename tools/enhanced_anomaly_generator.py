#!/usr/bin/env python3
"""
APMS Enhanced Data Generator with Machine-Level Anomalies
Generates realistic manufacturing metrics with programmable anomaly patterns
"""

import json
import time
import random
import os
import math
from datetime import datetime, timezone
import paho.mqtt.client as mqtt
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configurable via environment
MQTT_HOST = os.getenv("MQTT_HOST", "localhost")  # Use localhost for host machine access
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC_BASE = os.getenv("MQTT_TOPIC", "apms/v1/+/+/+")

class MachineAnomalySimulator:
    """Simulates various machine anomalies and failure patterns"""

    def __init__(self):
        self.anomalies = {}
        self.baseline_values = {
            "cycle_time_s": {"normal": (60, 120), "anomaly": (180, 300)},
            "temperature_c": {"normal": (25, 70), "anomaly": (85, 110)},
            "vibration_mm_s": {"normal": (0.1, 2.0), "anomaly": (5.0, 15.0)},
            "power_consumption_kw": {"normal": (3.0, 12.0), "anomaly": (15.0, 25.0)},
            "efficiency_pct": {"normal": (85, 98), "anomaly": (30, 70)}
        }

    def start_anomaly(self, machine_id, anomaly_type, severity="medium", duration_minutes=30):
        """Start an anomaly for a specific machine"""
        self.anomalies[machine_id] = {
            "type": anomaly_type,
            "severity": severity,
            "start_time": datetime.now(timezone.utc),
            "duration_minutes": duration_minutes,
            "progress": 0.0  # 0.0 to 1.0
        }
        print(f"🔥 Started {anomaly_type} anomaly for machine {machine_id} (severity: {severity})")

    def update_anomaly_progress(self, machine_id):
        """Update the progress of an ongoing anomaly"""
        if machine_id not in self.anomalies:
            return 0.0

        anomaly = self.anomalies[machine_id]
        elapsed = (datetime.now(timezone.utc) - anomaly["start_time"]).total_seconds() / 60
        progress = min(elapsed / anomaly["duration_minutes"], 1.0)
        anomaly["progress"] = progress

        # Remove completed anomalies
        if progress >= 1.0:
            del self.anomalies[machine_id]
            print(f"✅ Anomaly completed for machine {machine_id}")

        return progress

    def apply_anomaly_effect(self, machine_id, metric_name, normal_value):
        """Apply anomaly effect to a metric value"""
        if machine_id not in self.anomalies:
            return normal_value

        anomaly = self.anomalies[machine_id]
        progress = anomaly["progress"]
        anomaly_type = anomaly["type"]

        if metric_name not in self.baseline_values:
            return normal_value

        normal_range = self.baseline_values[metric_name]["normal"]
        anomaly_range = self.baseline_values[metric_name]["anomaly"]

        # Calculate anomaly intensity based on type and progress
        if anomaly_type == "gradual_overheat":
            intensity = progress  # Linear increase
        elif anomaly_type == "sudden_failure":
            intensity = 1.0 if progress > 0.5 else 0.0  # Sudden jump
        elif anomaly_type == "pressure_drop":
            intensity = progress * 0.8  # Gradual decrease
        elif anomaly_type == "vibration_spike":
            intensity = math.sin(progress * math.pi * 4) * 0.5 + 0.5  # Oscillating
        else:
            intensity = progress  # Default linear

        # Interpolate between normal and anomaly ranges
        normal_min, normal_max = normal_range
        anomaly_min, anomaly_max = anomaly_range

        min_val = normal_min + (anomaly_min - normal_min) * intensity
        max_val = normal_max + (anomaly_max - normal_max) * intensity

        # Generate value within the interpolated range
        if isinstance(normal_value, int):
            return random.randint(int(min_val), int(max_val))
        else:
            return round(random.uniform(min_val, max_val), 2)

# Global anomaly simulator instance
anomaly_simulator = MachineAnomalySimulator()

def generate_machine_metrics(edge_id, timestamp, machine_id=None):
    """Generate realistic machine metrics with anomaly support"""
    # Update anomaly progress if machine has active anomaly
    if machine_id:
        anomaly_simulator.update_anomaly_progress(machine_id)

    base_metrics = [
        {"name": "cycle_time_s", "value": round(random.uniform(60, 120), 2), "unit": "s"},
        {"name": "temperature_c", "value": round(random.uniform(25, 70), 2), "unit": "°C"},
        {"name": "vibration_mm_s", "value": round(random.uniform(0.1, 2.0), 2), "unit": "mm/s"},
        {"name": "power_consumption_kw", "value": round(random.uniform(3.0, 12.0), 2), "unit": "kW"},
        {"name": "efficiency_pct", "value": round(random.uniform(85, 98), 2), "unit": "%"},
        {"name": "parts_produced", "value": random.randint(5, 25), "unit": "count"},
        {"name": "downtime_s", "value": random.randint(0, 60), "unit": "s"},
        {"name": "quality_score", "value": round(random.uniform(90, 100), 2), "unit": "%"}
    ]

    # Apply anomaly effects if machine has active anomaly
    if machine_id and machine_id in anomaly_simulator.anomalies:
        for metric in base_metrics:
            metric["value"] = anomaly_simulator.apply_anomaly_effect(
                machine_id, metric["name"], metric["value"]
            )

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
        {"name": "defect_rate_pct", "value": round(random.uniform(0, 3), 2), "unit": "%"},
        {"name": "inspection_pass_rate", "value": round(random.uniform(94, 99), 2), "unit": "%"},
        {"name": "defect_type", "value": random.choice(defect_types), "unit": "category"},
        {"name": "measurement_accuracy_mm", "value": round(random.uniform(0.01, 0.05), 3), "unit": "mm"}
    ]

def create_sample_payload(site_id, edge_id, source, timestamp, machine_id=None):
    """Create a complete sample payload"""
    payload = {
        "ts": timestamp,
        "site_id": site_id,
        "edge_id": edge_id,
        "source": source,
        "metrics": []
    }

    if source == "machine":
        payload["metrics"] = generate_machine_metrics(edge_id, timestamp, machine_id)
    elif source == "system":
        payload["metrics"] = generate_system_metrics(edge_id, timestamp)
    elif source == "quality":
        payload["metrics"] = generate_quality_metrics(edge_id, timestamp)
    else:
        payload["metrics"] = generate_system_metrics(edge_id, timestamp)

    return payload

def simulate_random_anomalies():
    """Randomly trigger anomalies for demonstration"""
    anomaly_types = ["gradual_overheat", "sudden_failure", "pressure_drop", "vibration_spike"]
    machines = ["edge01", "edge02", "edge03", "edge04"]

    # 10% chance to start a new anomaly each cycle
    if random.random() < 0.1:
        machine_id = random.choice(machines)
        anomaly_type = random.choice(anomaly_types)
        severity = random.choice(["low", "medium", "high"])
        duration = random.randint(10, 60)  # 10-60 minutes

        anomaly_simulator.start_anomaly(machine_id, anomaly_type, severity, duration)

def on_connect(client, userdata, flags, rc):
    """Callback for when the client receives a CONNACK response from the server."""
    if rc == 0:
        print("✅ Connected to MQTT broker successfully")
    else:
        print(f"❌ Failed to connect to MQTT broker, return code {rc}")

def main():
    """Main data generation loop with anomaly simulation"""
    client = mqtt.Client()
    client.on_connect = on_connect

    print(f"🔌 Connecting to MQTT broker at {MQTT_HOST}:{MQTT_PORT}...")
    client.connect(MQTT_HOST, MQTT_PORT, 60)

    # Start the network loop
    client.loop_start()

    # Wait a bit for connection to establish
    time.sleep(2)

    sites = ["plantA", "plantB", "plantC"]
    edges = ["edge01", "edge02", "edge03", "edge04"]
    sources = ["machine", "system", "quality"]

    print("🚀 APMS Enhanced Data Generator with Anomaly Simulation Started")
    print(f"📡 Connected to MQTT broker at {MQTT_HOST}:{MQTT_PORT}")
    print("🔥 Anomaly simulation enabled - watch for machine failures!")
    print("📊 Generating diverse manufacturing metrics...")

    message_count = 0

    try:
        while True:
            # Simulate random anomalies
            simulate_random_anomalies()

            # Generate data for multiple sites, edges, and sources
            for site in sites:
                for edge in edges:
                    for source in sources:
                        timestamp = datetime.now(timezone.utc).isoformat()

                        # Use edge_id as machine_id for anomaly simulation
                        machine_id = edge if source == "machine" else None
                        payload = create_sample_payload(site, edge, source, timestamp, machine_id)
                        topic = f"apms/v1/{site}/{edge}/{source}"

                        client.publish(topic, json.dumps(payload), qos=1)
                        message_count += 1

                        # Show anomaly status
                        anomaly_status = ""
                        if machine_id and machine_id in anomaly_simulator.anomalies:
                            anomaly = anomaly_simulator.anomalies[machine_id]
                            anomaly_status = f" | 🔥 {anomaly['type']} ({anomaly['severity']})"

                        print(f"📤 {message_count} | {site}/{edge}/{source} | {len(payload['metrics'])} metrics{anomaly_status}")

            # Wait before next batch
            print(f"⏳ Waiting 10 seconds... (Active anomalies: {len(anomaly_simulator.anomalies)})")
            time.sleep(10)

    except KeyboardInterrupt:
        print(f"\n🛑 Generator stopped. Total messages sent: {message_count}")
        print(f"🔥 Anomalies simulated: {len(anomaly_simulator.anomalies)} active")
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    main()
