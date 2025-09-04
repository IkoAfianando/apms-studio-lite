#!/usr/bin/env python3
"""
APMS Studio Lite - Automated Data Seeder
Seeds the database with realistic sample data for all enhanced tables
"""

import json
import time
import random
import os
from datetime import datetime, timezone, timedelta
import paho.mqtt.client as mqtt
import psycopg2
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configurable via environment
MQTT_HOST = os.getenv("MQTT_HOST", "emqx")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
PG_DSN = os.getenv("PG_DSN", "dbname=apms user=apms password=pgpass host=postgres")
BASE_TOPIC = "apms/v1/plantA/edge01"

def wait_for_services():
    """Wait for MQTT broker and database to be ready"""
    print("⏳ Waiting for services to be ready...")

    # Wait for MQTT broker
    max_attempts = 30
    for attempt in range(max_attempts):
        try:
            client = mqtt.Client()
            client.connect(MQTT_HOST, MQTT_PORT, 60)
            client.disconnect()
            print("✅ MQTT broker ready")
            break
        except Exception as e:
            if attempt == max_attempts - 1:
                print(f"❌ Failed to connect to MQTT broker: {e}")
                return False
            print(f"⏳ Waiting for MQTT broker... ({attempt + 1}/{max_attempts})")
            time.sleep(2)

    # Wait for database
    max_attempts = 30
    for attempt in range(max_attempts):
        try:
            conn = psycopg2.connect(PG_DSN)
            conn.close()
            print("✅ Database ready")
            break
        except Exception as e:
            if attempt == max_attempts - 1:
                print(f"❌ Failed to connect to database: {e}")
                return False
            print(f"⏳ Waiting for database... ({attempt + 1}/{max_attempts})")
            time.sleep(2)

    return True

def generate_comprehensive_data():
    """Generate comprehensive sample data for all enhanced tables"""
    print("🚀 Starting comprehensive data seeding...")

    client = mqtt.Client()
    client.connect(MQTT_HOST, MQTT_PORT, 60)

    # Generate data for TODAY only to fill dashboard gaps
    now = datetime.now(timezone.utc)
    start_time = now.replace(hour=0, minute=0, second=0, microsecond=0)  # Start of today
    end_time = now

    total_intervals = 288  # Every 5 minutes for 24 hours
    interval_duration = timedelta(minutes=5)

    print(f"📊 Generating {total_intervals} data points for TODAY...")
    print(f"⏰ Time range: {start_time} to {end_time}")

    for i in range(total_intervals):
        current_time = start_time + (interval_duration * i)
        
        # Skip if current_time is in the future
        if current_time > end_time:
            break

        # Generate system metrics (most frequent)
        publish_system_metrics(client, current_time)

        # Generate production data (every 10 minutes instead of 15)
        if i % 2 == 0:
            publish_production_rates(client, current_time)

        # Generate inference data (every 5 minutes instead of 10)
        if i % 1 == 0:  # Every interval
            publish_inference_reports(client, current_time)

        # Generate camera status (every 15 minutes instead of 30)
        if i % 3 == 0:
            publish_camera_status(client, current_time)

        # Generate logs (more frequently)
        if random.random() < 0.25:  # 25% chance instead of 15%
            publish_machine_logs(client, current_time)

        # Generate alerts (more frequently)
        if random.random() < 0.12:  # 12% chance instead of 8%
            publish_system_alerts(client, current_time)

        # Generate downtime events (more frequently)
        if random.random() < 0.05:  # 5% chance instead of 3%
            publish_downtime_events(client, current_time)

        if i % 50 == 0:
            print(f"📈 Progress: {i}/{total_intervals} data points generated")

    # Generate some real-time data (last 5 minutes)
    print("🔄 Generating real-time data for last 5 minutes...")
    for i in range(10):
        current_time = end_time - timedelta(minutes=5-i)
        publish_system_metrics(client, current_time)
        if i % 2 == 0:
            publish_production_rates(client, current_time)
            publish_inference_reports(client, current_time)

    client.disconnect()
    print("✅ Data seeding completed successfully!")

def publish_system_metrics(client, timestamp):
    """Publish system metrics with realistic values"""
    
    # Publish system metrics for different edge devices
    edge_devices = ["edge01", "edge02", "edge03", "edge04"]
    
    for edge_id in edge_devices:
        # System metrics
        system_payload = {
            "ts": timestamp.isoformat(),
            "site_id": "plantA",
            "edge_id": edge_id,
            "source": "system",
            "metrics": [
                {"name": "cpu_usage_pct", "value": round(random.uniform(15, 85), 2), "unit": "%"},
                {"name": "memory_free_gb", "value": round(random.uniform(1, 13), 2), "unit": "GB"},
                {"name": "disk_write_mb_s", "value": round(random.uniform(5, 180), 2), "unit": "MB/s"},
                {"name": "disk_read_mb_s", "value": round(random.uniform(5, 180), 2), "unit": "MB/s"}
            ]
        }
        client.publish(f"apms/v1/plantA/{edge_id}/system", json.dumps(system_payload), qos=1)
        
        # Sensor metrics including temperature, vibration, and power consumption
        sensor_payload = {
            "ts": timestamp.isoformat(),
            "site_id": "plantA",
            "edge_id": edge_id,
            "source": "sensor",
            "metrics": [
                {"name": "temperature_c", "value": round(random.uniform(20, 80), 2), "unit": "°C"},
                {"name": "vibration_mm_s", "value": round(random.uniform(0.1, 5.0), 2), "unit": "mm/s"},
                {"name": "power_consumption_kw", "value": round(random.uniform(10, 50), 2), "unit": "kW"},
                {"name": "quality_score", "value": round(random.uniform(85, 99), 2), "unit": "%"}
            ]
        }
        client.publish(f"apms/v1/plantA/{edge_id}/sensors", json.dumps(sensor_payload), qos=1)

def publish_production_rates(client, timestamp):
    """Publish production rates for multiple machines across different edge devices"""
    machines = ["Seguin", "Dallas", "Houston", "Austin", "SanAntonio", "FortWorth"]
    edge_devices = ["edge01", "edge02", "edge03", "edge04"]
    
    # Generate production data for each machine across different edge devices
    for i, machine in enumerate(machines):
        edge_id = edge_devices[i % len(edge_devices)]
        
        # Realistic production patterns
        base_rate = random.uniform(88, 98)
        efficiency = base_rate + random.uniform(-3, 3)
        efficiency = max(85, min(100, efficiency))

        # Add cycle time based on machine
        cycle_times = {
            "Austin": 45,
            "Houston": 52,
            "Dallas": 38,
            "SanAntonio": 67,
            "FortWorth": 41,
            "Seguin": 48
        }
        cycle_time = cycle_times.get(machine, 50)

        payload = {
            "ts": timestamp.isoformat(),
            "site_id": "plantA",
            "edge_id": edge_id,
            "machine_id": machine,
            "production_rate": round(base_rate, 2),
            "efficiency_pct": round(efficiency, 2),
            "target_rate": 100.0,
            "actual_rate": round(base_rate * random.uniform(0.95, 1.05), 2),
            "downtime_minutes": random.randint(0, 45) if random.random() < 0.25 else 0,
            "cycle_time_seconds": cycle_time
        }
        client.publish(f"apms/v1/plantA/{edge_id}/production", json.dumps(payload), qos=1)

def publish_inference_reports(client, timestamp):
    """Publish AI inference reports with various models and types"""
    models = ["YOLOv5", "Mask R-CNN", "Faster R-CNN", "FaceNet", "Custom CNN", "EfficientDet"]
    types = ["object_detection", "defect_detection", "hazard_detection", "facial_recognition", "safety_compliance", "quality_control"]
    severities = ["Critical", "High", "Medium", "Low"]

    payload = {
        "ts": timestamp.isoformat(),
        "site_id": "plantA",
        "edge_id": "edge01",
        "model_name": random.choice(models),
        "inference_type": random.choice(types),
        "severity": random.choice(severities),
        "confidence": round(random.uniform(0.65, 0.98), 3),
        "details": {
            "bounding_box": [
                random.randint(0, 1920),
                random.randint(0, 1080),
                random.randint(30, 250),
                random.randint(30, 250)
            ],
            "class_id": random.randint(1, 15),
            "class_name": f"class_{random.randint(1, 15)}",
            "processing_time_ms": random.randint(40, 180)
        }
    }
    client.publish(f"{BASE_TOPIC}/inference", json.dumps(payload), qos=1)

def publish_camera_status(client, timestamp):
    """Publish camera status updates"""
    camera_id = f"cam_{random.randint(1, 20)}"
    statuses = ["online", "offline", "maintenance"]
    weights = [0.88, 0.08, 0.04]  # Bias towards online
    status = random.choices(statuses, weights=weights)[0]

    payload = {
        "ts": timestamp.isoformat(),
        "site_id": "plantA",
        "edge_id": "edge01",
        "camera_id": camera_id,
        "status": status,
        "fps": round(random.uniform(24, 30), 2) if status == "online" else None,
        "resolution": random.choice(["1920x1080", "1280x720", "640x480"]) if status == "online" else None
    }
    client.publish(f"{BASE_TOPIC}/camera", json.dumps(payload), qos=1)

def publish_machine_logs(client, timestamp):
    """Publish machine logs with various levels and components"""
    log_levels = ["INFO", "WARNING", "ERROR", "CRITICAL"]
    components = ["vision_system", "plc", "edge_device", "camera_feed", "ai_processor", "network"]
    messages = [
        "Vision system processing completed successfully",
        "PLC communication established",
        "Camera feed quality optimized automatically",
        "AI model inference completed",
        "Memory usage within normal parameters",
        "Network latency detected and compensated",
        "Calibration routine executed successfully",
        "System health check passed",
        "Backup process completed",
        "Configuration updated"
    ]

    payload = {
        "ts": timestamp.isoformat(),
        "site_id": "plantA",
        "edge_id": "edge01",
        "machine_id": f"machine_{random.randint(1,6)}",
        "log_level": random.choice(log_levels),
        "message": random.choice(messages),
        "component": random.choice(components),
        "details": {
            "process_id": random.randint(1000, 9999),
            "thread_id": random.randint(1, 16),
            "memory_mb": random.randint(100, 2000)
        }
    }
    client.publish(f"{BASE_TOPIC}/logs", json.dumps(payload), qos=1)

def publish_system_alerts(client, timestamp):
    """Publish system alerts with various types and severities"""
    alert_types = ["cpu_high", "memory_low", "disk_io", "inference_failure", "network_issue", "camera_offline"]
    severities = ["info", "warning", "error", "critical"]
    messages = [
        "CPU usage sustained above 80% threshold",
        "Available memory dropped below 25%",
        "Disk I/O performance significantly degraded",
        "AI inference model failed to load",
        "Network connectivity interrupted",
        "Camera feed lost - attempting reconnection",
        "System temperature exceeded safe limits",
        "Database connection pool exhausted"
    ]

    payload = {
        "ts": timestamp.isoformat(),
        "site_id": "plantA",
        "edge_id": "edge01",
        "alert_type": random.choice(alert_types),
        "severity": random.choice(severities),
        "message": random.choice(messages),
        "acknowledged": random.random() < 0.75  # 75% acknowledged
    }
    client.publish(f"{BASE_TOPIC}/alerts", json.dumps(payload), qos=1)

def publish_downtime_events(client, timestamp):
    """Publish downtime events with realistic durations"""
    categories = ["maintenance", "failure", "operator_error", "power_outage", "material_shortage", "calibration"]
    severities = ["minor", "major", "critical"]
    reasons = [
        "Scheduled preventive maintenance",
        "Equipment motor failure detected",
        "Operator training session in progress",
        "Power supply interruption occurred",
        "Raw material feed system issue",
        "Quality calibration required",
        "Software update deployment",
        "Network configuration change"
    ]

    # Random duration based on category
    category_durations = {
        "maintenance": (30, 120),
        "failure": (60, 240),
        "operator_error": (15, 90),
        "power_outage": (5, 60),
        "material_shortage": (20, 180),
        "calibration": (10, 45)
    }

    category = random.choice(categories)
    min_duration, max_duration = category_durations[category]
    duration_minutes = random.randint(min_duration, max_duration)

    resolved = random.random() < 0.85  # 85% resolved

    payload = {
        "ts_start": timestamp.isoformat(),
        "ts_end": (timestamp + timedelta(minutes=duration_minutes)).isoformat() if resolved else None,
        "site_id": "plantA",
        "edge_id": "edge01",
        "machine_id": f"machine_{random.randint(1,6)}",
        "reason_category": category,
        "reason_details": random.choice(reasons),
        "severity": random.choice(severities),
        "resolved": resolved
    }
    client.publish(f"{BASE_TOPIC}/downtime", json.dumps(payload), qos=1)

def insert_static_data():
    """Insert static data directly to database for immediate dashboard population"""
    print("📝 Inserting static data directly to database...")

    try:
        conn = psycopg2.connect(PG_DSN)
        conn.autocommit = True
        cur = conn.cursor()

        # Insert machines
        print("🔧 Inserting machines...")
        machines_data = [
            ('M001', 'Production Line A', 1, 'assembly'),
            ('M002', 'Quality Control Station', 1, 'inspection'),
            ('M003', 'Packaging Unit', 1, 'packaging'),
            ('M004', 'Conveyor System', 1, 'transport'),
            ('M005', 'Robot Arm', 1, 'automation')
        ]
        for code, name, site_id, mtype in machines_data:
            cur.execute(
                "INSERT INTO machine (code, name, site_id, type) VALUES (%s, %s, %s, %s) ON CONFLICT (code) DO NOTHING",
                (code, name, site_id, mtype)
            )

        # Insert events
        print("📅 Inserting events...")
        now = datetime.now(timezone.utc)
        events_data = [
            (now, 'production_start', 'operator_1', 1, '{"shift": "morning"}'),
            (now - timedelta(hours=1), 'maintenance_complete', 'technician_1', 2, '{"duration_minutes": 45}'),
            (now - timedelta(hours=2), 'quality_check', 'qc_operator', 3, '{"result": "pass"}'),
            (now - timedelta(hours=3), 'system_restart', 'admin', None, '{"reason": "scheduled"}'),
            (now - timedelta(hours=4), 'alarm_triggered', None, 4, '{"alarm_type": "overheat"}')
        ]
        for ts, event_type, operator, machine_id, meta in events_data:
            cur.execute(
                "INSERT INTO event (timestamp, event_type, operator, machine_id, meta) VALUES (%s, %s, %s, %s, %s)",
                (ts, event_type, operator, machine_id, meta)
            )

        # Insert incidents
        print("⚠️ Inserting incidents...")
        incidents_data = [
            (1, 'equipment_failure', 'high', 'resolved', now - timedelta(hours=5), 'Motor overheating detected'),
            (2, 'quality_issue', 'medium', 'investigating', now - timedelta(hours=2), 'Defect rate above threshold'),
            (3, 'maintenance_required', 'low', 'scheduled', now - timedelta(hours=1), 'Routine maintenance due'),
            (4, 'operator_error', 'medium', 'resolved', now - timedelta(hours=6), 'Incorrect setup procedure'),
            (5, 'system_error', 'critical', 'resolved', now - timedelta(hours=3), 'Network connectivity lost')
        ]
        for machine_id, category, severity, status, start_time, description in incidents_data:
            cur.execute(
                "INSERT INTO incident (machine_id, category, severity, status, start_time, description) VALUES (%s, %s, %s, %s, %s, %s)",
                (machine_id, category, severity, status, start_time, description)
            )

        # Insert inference records
        print("🤖 Inserting inference records...")
        inference_data = [
            (1, 'YOLOv5', 'v1.0', 'high', 'defect_detected', 'Surface defect found on product'),
            (2, 'EfficientDet', 'v2.1', 'medium', 'anomaly_detected', 'Unusual vibration pattern'),
            (3, 'FaceNet', 'v1.5', 'low', 'normal_operation', 'All systems operating normally'),
            (4, 'Custom CNN', 'v3.0', 'high', 'safety_violation', 'PPE not detected'),
            (5, 'Mask R-CNN', 'v2.0', 'critical', 'hazard_detected', 'Potential safety hazard identified')
        ]
        for machine_id, model_name, model_version, severity, detection, summary in inference_data:
            cur.execute(
                "INSERT INTO inference (machine_id, model_name, model_version, severity, detection, summary) VALUES (%s, %s, %s, %s, %s, %s)",
                (machine_id, model_name, model_version, severity, detection, summary)
            )

        # Insert machine logs
        print("📋 Inserting machine logs...")
        logs_data = [
            (now, 'plantA', 'edge01', 'machine_1', 'INFO', 'Vision system processing completed successfully', 'vision_system'),
            (now - timedelta(hours=1), 'plantA', 'edge01', 'machine_2', 'WARNING', 'PLC communication established', 'plc'),
            (now - timedelta(hours=2), 'plantA', 'edge01', 'machine_3', 'ERROR', 'Camera feed quality optimized automatically', 'camera_feed')
        ]
        for ts, site_id, edge_id, machine_id, log_level, message, component in logs_data:
            cur.execute(
                "INSERT INTO machine_logs (ts, site_id, edge_id, machine_id, log_level, message, component) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (ts, site_id, edge_id, machine_id, log_level, message, component)
            )

        # Insert system alerts
        print("🚨 Inserting system alerts...")
        alerts_data = [
            (now, 'plantA', 'edge01', 'cpu_high', 'warning', 'CPU usage sustained above 80% threshold', False),
            (now - timedelta(minutes=30), 'plantA', 'edge01', 'memory_low', 'error', 'Available memory dropped below 25%', True),
            (now - timedelta(hours=2), 'plantA', 'edge01', 'disk_io', 'critical', 'Disk I/O performance significantly degraded', False)
        ]
        for ts, site_id, edge_id, alert_type, severity, message, acknowledged in alerts_data:
            cur.execute(
                "INSERT INTO system_alerts (ts, site_id, edge_id, alert_type, severity, message, acknowledged) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (ts, site_id, edge_id, alert_type, severity, message, acknowledged)
            )

        # Insert downtime events
        print("⏱️ Inserting downtime events...")
        downtime_data = [
            (now - timedelta(hours=4), now - timedelta(hours=3), 'plantA', 'edge01', 'machine_1', 'maintenance', 'Scheduled preventive maintenance', 60, 'minor', True),
            (now - timedelta(hours=6), now - timedelta(hours=5), 'plantA', 'edge01', 'machine_2', 'failure', 'Equipment motor failure detected', 60, 'major', True),
            (now - timedelta(hours=1), None, 'plantA', 'edge01', 'machine_3', 'calibration', 'Quality calibration required', None, 'minor', False)
        ]
        for ts_start, ts_end, site_id, edge_id, machine_id, reason_category, reason_details, duration, severity, resolved in downtime_data:
            cur.execute(
                "INSERT INTO downtime_events (ts_start, ts_end, site_id, edge_id, machine_id, reason_category, reason_details, duration_minutes, severity, resolved) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (ts_start, ts_end, site_id, edge_id, machine_id, reason_category, reason_details, duration, severity, resolved)
            )

        # Insert inference reports
        print("📊 Inserting inference reports...")
        inference_reports_data = [
            (now, 'plantA', 'edge01', 'YOLOv5', 'object_detection', 'High', 0.85),
            (now - timedelta(minutes=15), 'plantA', 'edge01', 'EfficientDet', 'defect_detection', 'Medium', 0.78),
            (now - timedelta(minutes=30), 'plantA', 'edge01', 'FaceNet', 'facial_recognition', 'Low', 0.92),
            (now - timedelta(minutes=45), 'plantA', 'edge01', 'Custom CNN', 'quality_control', 'High', 0.88),
            (now - timedelta(hours=1), 'plantA', 'edge01', 'Mask R-CNN', 'hazard_detection', 'Critical', 0.95)
        ]
        for ts, site_id, edge_id, model_name, inference_type, severity, confidence in inference_reports_data:
            cur.execute(
                "INSERT INTO inference_reports (ts, site_id, edge_id, model_name, inference_type, severity, confidence) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (ts, site_id, edge_id, model_name, inference_type, severity, confidence)
            )

        # Insert production rates
        print("🏭 Inserting production rates...")
        production_data = [
            (now, 'plantA', 'edge01', 'Austin', 95.5, 94.2, 100.0, 97.8, 0, 45),
            (now - timedelta(minutes=15), 'plantA', 'edge01', 'Houston', 92.3, 91.8, 100.0, 94.1, 5, 52),
            (now - timedelta(minutes=30), 'plantA', 'edge01', 'Dallas', 96.7, 95.3, 100.0, 98.2, 0, 38),
            (now - timedelta(minutes=45), 'plantA', 'edge01', 'SanAntonio', 88.9, 87.5, 100.0, 91.3, 15, 67),
            (now - timedelta(hours=1), 'plantA', 'edge01', 'FortWorth', 93.4, 92.1, 100.0, 95.7, 3, 41)
        ]
        for ts, site_id, edge_id, machine_id, production_rate, efficiency_pct, target_rate, actual_rate, downtime_minutes, cycle_time in production_data:
            cur.execute(
                "INSERT INTO production_rates (ts, site_id, edge_id, machine_id, production_rate, efficiency_pct, target_rate, actual_rate, downtime_minutes, cycle_time_seconds) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (ts, site_id, edge_id, machine_id, production_rate, efficiency_pct, target_rate, actual_rate, downtime_minutes, cycle_time)
            )

        # Insert camera status
        print("📹 Inserting camera status...")
        camera_data = [
            (now, 'plantA', 'edge01', 'cam_1', 'online', 28.5, '1920x1080', now),
            (now - timedelta(minutes=10), 'plantA', 'edge01', 'cam_2', 'online', 29.2, '1280x720', now - timedelta(minutes=10)),
            (now - timedelta(minutes=20), 'plantA', 'edge01', 'cam_3', 'online', 27.8, '1920x1080', now - timedelta(minutes=20)),
            (now - timedelta(minutes=30), 'plantA', 'edge01', 'cam_4', 'maintenance', None, None, now - timedelta(minutes=30)),
            (now - timedelta(minutes=40), 'plantA', 'edge01', 'cam_5', 'online', 26.9, '640x480', now - timedelta(minutes=40))
        ]
        for ts, site_id, edge_id, camera_id, status, fps, resolution, last_seen in camera_data:
            cur.execute(
                "INSERT INTO camera_status (ts, site_id, edge_id, camera_id, status, fps, resolution, last_seen) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (ts, site_id, edge_id, camera_id, status, fps, resolution, last_seen)
            )

        # Insert edge devices
        print("🔌 Inserting edge devices...")
        edge_devices_data = [
            ('edge01', 'plantA', 'active', 45.2, 67.8, 12),
            ('edge02', 'plantA', 'active', 38.9, 72.3, 8),
            ('edge03', 'plantA', 'maintenance', 0.0, 0.0, 0),
            ('edge04', 'plantB', 'active', 52.1, 58.9, 15),
            ('edge05', 'plantB', 'active', 41.7, 63.2, 10)
        ]
        for device_id, site_id, status, cpu_usage, memory_usage, network_latency_ms in edge_devices_data:
            cur.execute(
                "INSERT INTO edge_devices (device_id, site_id, status, cpu_usage, memory_usage, network_latency_ms) VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (device_id) DO NOTHING",
                (device_id, site_id, status, cpu_usage, memory_usage, network_latency_ms)
            )

        # Insert ingestion metrics
        print("📊 Inserting ingestion metrics...")
        ingestion_data = [
            (now, 'mqtt_broker', 1250, 45, 0.98),
            (now - timedelta(minutes=5), 'mqtt_broker', 1180, 42, 0.99),
            (now - timedelta(minutes=10), 'mqtt_broker', 1320, 48, 0.97),
            (now - timedelta(minutes=15), 'mqtt_broker', 1150, 41, 0.99),
            (now - timedelta(minutes=20), 'mqtt_broker', 1280, 46, 0.98)
        ]
        for ts, source, records_ingested, processing_time_ms, success_rate in ingestion_data:
            cur.execute(
                "INSERT INTO ingestion_metrics (ts, source, records_ingested, processing_time_ms, success_rate) VALUES (%s, %s, %s, %s, %s)",
                (ts, source, records_ingested, processing_time_ms, success_rate)
            )

        # Insert recent system alerts
        print("🚨 Inserting recent system alerts...")
        recent_alerts_data = [
            (now, 'plantA', 'edge01', 'high_cpu', 'warning', 'CPU usage above 80% on edge01', False),
            (now - timedelta(minutes=2), 'plantA', 'edge01', 'memory_warning', 'info', 'Memory usage approaching limit', True),
            (now - timedelta(minutes=5), 'plantA', 'edge01', 'network_latency', 'warning', 'Network latency increased', False),
            (now - timedelta(minutes=8), 'plantA', 'edge02', 'disk_space', 'error', 'Disk space low on edge02', False),
            (now - timedelta(minutes=12), 'plantA', 'edge01', 'ai_inference', 'info', 'AI model performance optimal', True)
        ]
        for ts, site_id, edge_id, alert_type, severity, message, acknowledged in recent_alerts_data:
            cur.execute(
                "INSERT INTO system_alerts (ts, site_id, edge_id, alert_type, severity, message, acknowledged) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (ts, site_id, edge_id, alert_type, severity, message, acknowledged)
            )

        cur.close()
        conn.close()
        print("✅ Static data inserted successfully!")

    except Exception as e:
        print(f"❌ Error inserting static data: {e}")
        return False

    return True

def main():
    """Main seeder function"""
    print("🌟 APMS Studio Lite - Automated Data Seeder")
    print("=" * 50)

    if not wait_for_services():
        print("❌ Services not ready. Exiting.")
        return 1

    try:
        # Insert static data first for immediate dashboard population
        if not insert_static_data():
            print("❌ Failed to insert static data")
            return 1

        # Then generate comprehensive MQTT-based data
        generate_comprehensive_data()
        print("\n🎉 Seeding completed successfully!")
        print("📊 Dashboard is now ready with comprehensive sample data")
        return 0
    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        return 1

if __name__ == "__main__":
    exit(main())
