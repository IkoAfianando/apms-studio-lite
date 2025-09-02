import os, json, psycopg2, paho.mqtt.client as mqtt
from dateutil import parser as dt

MQTT_HOST = os.getenv("MQTT_HOST","emqx")
MQTT_PORT = int(os.getenv("MQTT_PORT","1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC","apms/v1/+/+/+")
PG_DSN = os.getenv("PG_DSN","dbname=apms user=apms password=pgpass host=postgres")

conn = psycopg2.connect(PG_DSN)
conn.autocommit = True

print("Ingestor starting…", flush=True)

def on_connect(client, userdata, flags, rc, props=None):
    print("MQTT connected rc=", rc, " subscribing to:", MQTT_TOPIC, flush=True)
    client.subscribe(MQTT_TOPIC, qos=1)

def insert_metric(cur, ts, site, edge, source, m):
    name = m.get("name"); unit = m.get("unit")
    val = m.get("value"); val_num = None; val_text = None
    if isinstance(val, (int, float)):
        val_num = float(val)
    else:
        val_text = None if val is None else str(val)
    cur.execute(
        "INSERT INTO metrics_raw(ts,site_id,edge_id,source,name,val_num,val_text,unit) "
        "VALUES (%s,%s,%s,%s,%s,%s,%s,%s) "
        "ON CONFLICT (ts,site_id,edge_id,source,name) DO UPDATE SET "
        "val_num=EXCLUDED.val_num, val_text=EXCLUDED.val_text, unit=EXCLUDED.unit",
        (ts, site, edge, source, name, val_num, val_text, unit)
    )

def on_message(client, userdata, msg):
    print(f"RX {msg.topic}: {msg.payload[:200]}", flush=True)
    try:
        payload = json.loads(msg.payload.decode("utf-8"))
        ts = dt.parse(payload["ts"])
        site = payload["site_id"]
        edge = payload["edge_id"]
        source = payload.get("source","plc")
        metrics = payload.get("metrics", [])
        with conn.cursor() as cur:
            for m in metrics:
                insert_metric(cur, ts, site, edge, source, m)
        print(f"Inserted {len(metrics)} metrics", flush=True)
    except Exception as e:
        print("Error ingesting message:", e)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect(MQTT_HOST, MQTT_PORT, 60)
client.loop_forever()
