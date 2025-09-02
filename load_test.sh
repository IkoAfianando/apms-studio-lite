#!/bin/bash

echo "🔥 Starting Load Test with Multiple Publishers..."

# Start 5 concurrent publishers
for i in {1..5}; do
    docker run --rm --network apms-studio-lite_default \
      -v $(pwd)/tools:/tools \
      -e MQTT_HOST=emqx \
      --name publisher_$i \
      python:3.11-slim \
      bash -c "
        pip install paho-mqtt python-dotenv &&
        cd /tools &&
        python -c '
import json, time, random, paho.mqtt.client as mqtt
client = mqtt.Client()
client.connect(\"emqx\", 1883, 60)
while True:
    payload = {
        \"ts\": time.strftime(\"%Y-%m-%dT%H:%M:%SZ\", time.gmtime()),
        \"site_id\": f\"plant{random.randint(1,3)}\",
        \"edge_id\": f\"edge{random.randint(1,4):02d}\",
        \"source\": \"machine\",
        \"metrics\": [
            {\"name\": \"cycle_time_s\", \"value\": random.uniform(50, 200), \"unit\": \"s\"},
            {\"name\": \"temperature_c\", \"value\": random.uniform(20, 80), \"unit\": \"°C\"}
        ]
    }
    site_id = payload[\"site_id\"]
    edge_id = payload[\"edge_id\"]
    topic = f\"apms/v1/{site_id}/{edge_id}/machine\"
    client.publish(topic, json.dumps(payload), qos=1)
    time.sleep(1)
        '" &
done

echo "📊 Load test running... Press Ctrl+C to stop"
trap 'echo "🛑 Stopping load test..."; pkill -f "python.*mqtt"; exit' INT
wait
