import os
import json
import logging
import signal
import sys
import time
from typing import List, Optional, Union
import psycopg2
import paho.mqtt.client as mqtt
from dateutil import parser as dt
from pydantic import BaseModel, ValidationError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Environment variables with defaults
MQTT_HOST = os.getenv("MQTT_HOST", "emqx")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "apms/v1/+/+/+")
PG_DSN = os.getenv("PG_DSN", "dbname=apms user=apms password=pgpass host=postgres")

# Pydantic models for payload validation
class Metric(BaseModel):
    name: str
    value: Union[int, float, str, None]
    unit: Optional[str] = None

class Payload(BaseModel):
    ts: str
    site_id: str
    edge_id: str
    source: Optional[str] = "plc"
    metrics: List[Metric]

# Global variables
conn = None
client = None

def connect_db():
    global conn
    while True:
        try:
            conn = psycopg2.connect(PG_DSN)
            conn.autocommit = True
            logger.info("Database connected successfully")
            break
        except psycopg2.Error as e:
            logger.error(f"Database connection failed: {e}")
            time.sleep(5)

def on_connect(client, userdata, flags, rc, properties=None):
    if rc == 0:
        logger.info(f"MQTT connected, subscribing to: {MQTT_TOPIC}")
        client.subscribe(MQTT_TOPIC, qos=1)
    else:
        logger.error(f"MQTT connection failed with code {rc}")

def insert_metric(cur, ts, site, edge, source, m):
    name = m.name
    unit = m.unit
    val = m.value
    val_num = None
    val_text = None
    if isinstance(val, (int, float)):
        val_num = float(val)
    else:
        val_text = str(val) if val is not None else None
    cur.execute(
        "INSERT INTO metrics_raw(ts,site_id,edge_id,source,name,val_num,val_text,unit) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s) "
        "ON CONFLICT (ts,site_id,edge_id,source,name) DO UPDATE SET "
        "val_num=EXCLUDED.val_num, val_text=EXCLUDED.val_text, unit=EXCLUDED.unit",
        (ts, site, edge, source, name, val_num, val_text, unit)
    )

def on_message(client, userdata, msg):
    logger.info(f"Received message on {msg.topic}: {msg.payload[:200].decode('utf-8')}")
    try:
        payload_data = json.loads(msg.payload.decode("utf-8"))
        payload = Payload(**payload_data)
        ts = dt.parse(payload.ts)
        site = payload.site_id
        edge = payload.edge_id
        source = payload.source
        metrics = payload.metrics
        with conn.cursor() as cur:
            for m in metrics:
                insert_metric(cur, ts, site, edge, source, m)
        logger.info(f"Inserted {len(metrics)} metrics successfully")
    except ValidationError as e:
        logger.error(f"Payload validation error: {e}")
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error: {e}")
    except Exception as e:
        logger.error(f"Error processing message: {e}")

def signal_handler(sig, frame):
    logger.info("Shutting down gracefully...")
    if client:
        client.disconnect()
    if conn:
        conn.close()
    sys.exit(0)

if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    logger.info("Ingestor starting...")
    logger.info(f"MQTT_HOST: {MQTT_HOST}, MQTT_PORT: {MQTT_PORT}, MQTT_TOPIC: {MQTT_TOPIC}")

    connect_db()

    try:
        client = mqtt.Client()
        client.on_connect = on_connect
        client.on_message = on_message
        logger.info("MQTT client initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize MQTT client: {e}")
        sys.exit(1)

    while True:
        try:
            logger.info(f"Attempting to connect to MQTT broker at {MQTT_HOST}:{MQTT_PORT}")
            if client.is_connected():
                client.disconnect()
                time.sleep(1)
            client.connect(MQTT_HOST, MQTT_PORT, 60)
            logger.info("MQTT connection successful, starting message loop...")
            client.loop_forever()
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt, shutting down...")
            break
        except Exception as e:
            logger.error(f"MQTT connection error: {e}, retrying in 5 seconds...")
            time.sleep(5)
