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
TOPIC = os.getenv("MQTT_TOPIC", "apms/v1/plantA/edge01/system")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect(MQTT_HOST, MQTT_PORT, 60)

def now_iso():
    return datetime.now(timezone.utc).isoformat()

while True:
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
    client.publish(TOPIC, json.dumps(payload), qos=1)
    print("Published sample metrics →", payload["ts"])
    time.sleep(5)
