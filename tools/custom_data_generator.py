import json
import time
import random
import os
from datetime import datetime, timezone
import paho.mqtt.client as mqtt
from dotenv import load_dotenv

load_dotenv()

MQTT_HOST = os.getenv("MQTT_HOST", "emqx")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))

def generate_realistic_machine_data(edge_id, timestamp):
    """Generate realistic manufacturing data with patterns"""
    base_temp = 25 + random.uniform(-5, 15)  # Base temperature with variation
    efficiency = 85 + random.uniform(-10, 10)  # Efficiency with normal variation

    # Simulate machine wear over time (gradually increasing temperature)
    hours = int(timestamp.split('T')[1].split(':')[0])
    wear_factor = hours / 24.0  # 0 to 1 throughout the day
    temp_increase = wear_factor * 20  # Up to 20°C increase

    return [
        {"name": "cycle_time_s", "value": round(random.uniform(60, 180), 2), "unit": "s"},
        {"name": "temperature_c", "value": round(base_temp + temp_increase, 2), "unit": "°C"},
        {"name": "vibration_mm_s", "value": round(random.uniform(0.5, 8.0), 2), "unit": "mm/s"},
        {"name": "power_consumption_kw", "value": round(random.uniform(1.5, 12.0), 2), "unit": "kW"},
        {"name": "efficiency_pct", "value": round(efficiency, 2), "unit": "%"},
        {"name": "parts_produced", "value": random.randint(5, 25), "unit": "count"},
        {"name": "downtime_s", "value": random.randint(0, 120), "unit": "s"}
    ]

def main():
    client = mqtt.Client()
    client.connect(MQTT_HOST, MQTT_PORT, 60)

    sites = ["plantA", "plantB", "plantC"]
    edges = ["edge01", "edge02", "edge03", "edge04"]

    print("🎯 Starting Custom Realistic Data Generator...")

    try:
        while True:
            for site in sites:
                for edge in edges:
                    timestamp = datetime.now(timezone.utc).isoformat()

                    payload = {
                        "ts": timestamp,
                        "site_id": site,
                        "edge_id": edge,
                        "source": "machine",
                        "metrics": generate_realistic_machine_data(edge, timestamp)
                    }

                    topic = f"apms/v1/{site}/{edge}/machine"
                    client.publish(topic, json.dumps(payload), qos=1)

                    print(f"📤 {site}/{edge}: {len(payload['metrics'])} metrics")

            print("⏳ Waiting 5 seconds...")
            time.sleep(5)

    except KeyboardInterrupt:
        print("\n🛑 Generator stopped")
        client.disconnect()

if __name__ == "__main__":
    main()
