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
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "apms/v1/+/+/+")  # Subscribe to all subtopics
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

# Enhanced models for new data types
class MachineLog(BaseModel):
    ts: str
    site_id: str
    edge_id: str
    machine_id: str
    log_level: str
    message: str
    component: Optional[str] = None
    details: Optional[dict] = None

class ProductionRate(BaseModel):
    ts: str
    site_id: str
    edge_id: str
    machine_id: str
    production_rate: Optional[float] = None
    efficiency_pct: Optional[float] = None
    target_rate: Optional[float] = None
    actual_rate: Optional[float] = None
    downtime_minutes: Optional[int] = 0
    cycle_time_seconds: Optional[int] = 50

class InferenceReport(BaseModel):
    ts: str
    site_id: str
    edge_id: str
    model_name: str
    inference_type: str
    severity: str
    confidence: Optional[float] = None
    details: Optional[dict] = None

class CameraStatus(BaseModel):
    ts: str
    site_id: str
    edge_id: str
    camera_id: str
    status: str
    fps: Optional[float] = None
    resolution: Optional[str] = None

class DowntimeEvent(BaseModel):
    ts_start: str
    ts_end: Optional[str] = None
    site_id: str
    edge_id: str
    machine_id: str
    reason_category: str
    reason_details: Optional[str] = None
    severity: Optional[str] = None
    resolved: Optional[bool] = False

class SystemAlert(BaseModel):
    ts: str
    site_id: str
    edge_id: str
    alert_type: str
    severity: str
    message: str
    acknowledged: Optional[bool] = False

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

def insert_machine_log(cur, log_data):
    cur.execute(
        "INSERT INTO machine_logs(ts, site_id, edge_id, machine_id, log_level, message, component, details) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        (dt.parse(log_data.ts), log_data.site_id, log_data.edge_id, log_data.machine_id,
         log_data.log_level, log_data.message, log_data.component, json.dumps(log_data.details) if log_data.details else None)
    )

def insert_production_rate(cur, prod_data):
    cur.execute(
        "INSERT INTO production_rates(ts, site_id, edge_id, machine_id, production_rate, efficiency_pct, target_rate, actual_rate, downtime_minutes, cycle_time_seconds) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (dt.parse(prod_data.ts), prod_data.site_id, prod_data.edge_id, prod_data.machine_id,
         prod_data.production_rate, prod_data.efficiency_pct, prod_data.target_rate,
         prod_data.actual_rate, prod_data.downtime_minutes, getattr(prod_data, 'cycle_time_seconds', 50))
    )

def insert_inference_report(cur, inf_data):
    cur.execute(
        "INSERT INTO inference_reports(ts, site_id, edge_id, model_name, inference_type, severity, confidence, details) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        (dt.parse(inf_data.ts), inf_data.site_id, inf_data.edge_id, inf_data.model_name,
         inf_data.inference_type, inf_data.severity, inf_data.confidence,
         json.dumps(inf_data.details) if inf_data.details else None)
    )

def insert_camera_status(cur, cam_data):
    cur.execute(
        "INSERT INTO camera_status(ts, site_id, edge_id, camera_id, status, fps, resolution, last_seen) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        (dt.parse(cam_data.ts), cam_data.site_id, cam_data.edge_id, cam_data.camera_id,
         cam_data.status, cam_data.fps, cam_data.resolution, dt.parse(cam_data.ts))
    )

def insert_downtime_event(cur, down_data):
    ts_end = dt.parse(down_data.ts_end) if down_data.ts_end else None
    duration = None
    if ts_end:
        duration = int((ts_end - dt.parse(down_data.ts_start)).total_seconds() / 60)
    cur.execute(
        "INSERT INTO downtime_events(ts_start, ts_end, site_id, edge_id, machine_id, reason_category, reason_details, duration_minutes, severity, resolved) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (dt.parse(down_data.ts_start), ts_end, down_data.site_id, down_data.edge_id,
         down_data.machine_id, down_data.reason_category, down_data.reason_details,
         duration, down_data.severity, down_data.resolved)
    )

def insert_system_alert(cur, alert_data):
    cur.execute(
        "INSERT INTO system_alerts(ts, site_id, edge_id, alert_type, severity, message, acknowledged) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (dt.parse(alert_data.ts), alert_data.site_id, alert_data.edge_id, alert_data.alert_type,
         alert_data.severity, alert_data.message, alert_data.acknowledged)
    )

def on_message(client, userdata, msg):
    logger.info(f"Received message on {msg.topic}: {msg.payload[:200].decode('utf-8')}")
    try:
        payload_data = json.loads(msg.payload.decode("utf-8"))

        # Determine data type based on topic structure or payload content
        topic_parts = msg.topic.split('/')
        data_type = topic_parts[-1] if len(topic_parts) > 3 else 'metrics'

        if data_type == 'logs' or 'log_level' in payload_data:
            # Machine logs
            log_data = MachineLog(**payload_data)
            with conn.cursor() as cur:
                insert_machine_log(cur, log_data)
            logger.info("Inserted machine log successfully")

        elif data_type == 'production' or 'production_rate' in payload_data:
            # Production rates
            prod_data = ProductionRate(**payload_data)
            with conn.cursor() as cur:
                insert_production_rate(cur, prod_data)
            logger.info("Inserted production rate successfully")

        elif data_type == 'inference' or 'model_name' in payload_data:
            # Inference reports
            inf_data = InferenceReport(**payload_data)
            with conn.cursor() as cur:
                insert_inference_report(cur, inf_data)
            logger.info("Inserted inference report successfully")

        elif data_type == 'camera' or 'camera_id' in payload_data:
            # Camera status
            cam_data = CameraStatus(**payload_data)
            with conn.cursor() as cur:
                insert_camera_status(cur, cam_data)
            logger.info("Inserted camera status successfully")

        elif data_type == 'downtime' or 'ts_start' in payload_data:
            # Downtime events
            down_data = DowntimeEvent(**payload_data)
            with conn.cursor() as cur:
                insert_downtime_event(cur, down_data)
            logger.info("Inserted downtime event successfully")

        elif data_type == 'alerts' or 'alert_type' in payload_data:
            # System alerts
            alert_data = SystemAlert(**payload_data)
            with conn.cursor() as cur:
                insert_system_alert(cur, alert_data)
            logger.info("Inserted system alert successfully")

        else:
            # Default: metrics payload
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
