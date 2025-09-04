#!/usr/bin/env python3
"""
Simple MQTT Connection Test
"""

import paho.mqtt.client as mqtt
import time

def on_connect(client, userdata, flags, rc):
    print(f"Connected with result code {rc}")

def test_mqtt():
    client = mqtt.Client()
    client.on_connect = on_connect

    try:
        client.connect("localhost", 1883, 60)
        client.loop_start()
        time.sleep(2)
        client.loop_stop()
        print("✅ MQTT connection successful!")
        return True
    except Exception as e:
        print(f"❌ MQTT connection failed: {e}")
        return False

if __name__ == "__main__":
    test_mqtt()
