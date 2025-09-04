#!/usr/bin/env python3
"""
APMS Studio Lite - MongoDB Data Seeder
Seeds MongoDB with realistic APMS log data for dashboard visualization
"""

import random
import time
from datetime import datetime, timezone, timedelta
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import json

def wait_for_mongodb():
    """Wait for MongoDB to be ready"""
    print("⏳ Waiting for MongoDB to be ready...")
    
    max_attempts = 30
    for attempt in range(max_attempts):
        try:
            client = MongoClient('mongodb://admin:mongopass@mongodb:27017/')
            client.admin.command('ping')
            client.close()
            print("✅ MongoDB ready")
            return True
        except Exception as e:
            if attempt == max_attempts - 1:
                print(f"❌ Failed to connect to MongoDB: {e}")
                return False
            print(f"⏳ Waiting for MongoDB... ({attempt + 1}/{max_attempts})")
            time.sleep(2)
    
    return False

def seed_machine_logs(db, count=500):
    """Seed machine logs collection"""
    print(f"🔧 Seeding {count} machine log entries...")
    
    machines = ['1225-3', '4000-E', '4000-W', '6000-W', 'VMBK', 'STEEL123', 'RP1625', 'RP1225']
    levels = ['INFO', 'WARN', 'ERROR', 'DEBUG']
    components = ['motor', 'sensor', 'controller', 'hydraulics', 'vision_system', 'plc']
    
    messages = [
        'Machine operation started successfully',
        'Temperature reading within normal range',
        'Vibration sensor detected anomaly',
        'Production cycle completed',
        'Maintenance check required',
        'Calibration drift detected',
        'Safety interlock activated',
        'Material feed rate adjusted',
        'Quality inspection passed',
        'System backup completed',
        'Network connectivity restored',
        'Sensor reading out of range',
        'Emergency stop activated',
        'Production target achieved',
        'Scheduled maintenance due'
    ]
    
    logs = []
    base_time = datetime.now(timezone.utc) - timedelta(hours=24)
    
    for i in range(count):
        timestamp = base_time + timedelta(minutes=random.randint(0, 1440))  # Last 24 hours
        level = random.choice(levels)
        machine_id = random.choice(machines)
        component = random.choice(components)
        message = random.choice(messages)
        
        log_entry = {
            'timestamp': timestamp,
            'machine_id': machine_id,
            'level': level,
            'component': component,
            'message': message,
            'details': {
                'session_id': f'session_{random.randint(1000, 9999)}',
                'operator': random.choice(['James Smith', 'Maria Garcia', 'John Doe', 'Sarah Wilson']),
                'shift': random.choice(['morning', 'afternoon', 'night']),
                'production_line': random.choice(['Line A', 'Line B', 'Line C']),
                'error_code': f'E{random.randint(1000, 9999)}' if level == 'ERROR' else None
            },
            'severity': 'high' if level == 'ERROR' else ('medium' if level == 'WARN' else 'low'),
            'source': 'machine_controller'
        }
        
        logs.append(log_entry)
    
    db.machine_logs.insert_many(logs)
    print(f"✅ Inserted {len(logs)} machine log entries")

def seed_system_logs(db, count=300):
    """Seed system logs collection"""
    print(f"🖥️ Seeding {count} system log entries...")
    
    services = ['api-server', 'database', 'message-broker', 'file-system', 'auth-service', 'monitoring']
    levels = ['INFO', 'WARN', 'ERROR', 'DEBUG']
    
    messages = [
        'Service started successfully',
        'Database connection established',
        'API endpoint responding normally',
        'Memory usage above threshold',
        'Disk space running low',
        'Authentication token expired',
        'Cache invalidation completed',
        'Backup process initiated',
        'Configuration reload successful',
        'Health check passed',
        'Network timeout detected',
        'SSL certificate updated',
        'Load balancer failover',
        'Service dependency unavailable',
        'Performance optimization applied'
    ]
    
    logs = []
    base_time = datetime.now(timezone.utc) - timedelta(hours=12)
    
    for i in range(count):
        timestamp = base_time + timedelta(minutes=random.randint(0, 720))  # Last 12 hours
        service = random.choice(services)
        level = random.choice(levels)
        message = random.choice(messages)
        
        log_entry = {
            'timestamp': timestamp,
            'service': service,
            'level': level,
            'message': message,
            'details': {
                'process_id': random.randint(1000, 9999),
                'thread_id': random.randint(1, 32),
                'memory_mb': random.randint(100, 2000),
                'cpu_percent': random.uniform(10, 95),
                'request_id': f'req_{random.randint(10000, 99999)}'
            },
            'host': random.choice(['apms-server-01', 'apms-server-02', 'apms-server-03']),
            'environment': 'production'
        }
        
        logs.append(log_entry)
    
    db.system_logs.insert_many(logs)
    print(f"✅ Inserted {len(logs)} system log entries")

def seed_performance_logs(db, count=400):
    """Seed performance logs collection"""
    print(f"📊 Seeding {count} performance log entries...")
    
    metrics = [
        'cpu_utilization', 'memory_usage', 'disk_io', 'network_throughput',
        'response_time', 'throughput', 'error_rate', 'availability',
        'temperature', 'vibration', 'pressure', 'flow_rate'
    ]
    
    logs = []
    base_time = datetime.now(timezone.utc) - timedelta(hours=6)
    
    for i in range(count):
        timestamp = base_time + timedelta(minutes=random.randint(0, 360))  # Last 6 hours
        metric_name = random.choice(metrics)
        
        # Generate realistic values based on metric type
        if 'cpu' in metric_name or 'memory' in metric_name:
            value = random.uniform(20, 95)
            unit = '%'
        elif 'temperature' in metric_name:
            value = random.uniform(20, 85)
            unit = '°C'
        elif 'time' in metric_name:
            value = random.uniform(50, 500)
            unit = 'ms'
        elif 'rate' in metric_name:
            value = random.uniform(0, 100)
            unit = 'req/s'
        else:
            value = random.uniform(1, 1000)
            unit = 'units'
        
        log_entry = {
            'timestamp': timestamp,
            'metric_name': metric_name,
            'value': round(value, 2),
            'unit': unit,
            'source': random.choice(['machine_sensor', 'system_monitor', 'application']),
            'location': random.choice(['production_floor', 'server_room', 'control_center']),
            'tags': {
                'environment': 'production',
                'site': random.choice(['Gunter', 'Seguin', 'Conroe']),
                'machine_type': random.choice(['Radial Press', 'Variant', 'Wire Cage'])
            }
        }
        
        logs.append(log_entry)
    
    db.performance_logs.insert_many(logs)
    print(f"✅ Inserted {len(logs)} performance log entries")

def seed_sensor_readings(db, count=600):
    """Seed sensor readings collection"""
    print(f"🌡️ Seeding {count} sensor reading entries...")
    
    sensors = [
        {'id': 'TEMP-01', 'type': 'temperature', 'location': 'Production Line A', 'unit': '°C'},
        {'id': 'TEMP-02', 'type': 'temperature', 'location': 'Production Line B', 'unit': '°C'},
        {'id': 'HUM-01', 'type': 'humidity', 'location': 'Storage Area', 'unit': '%'},
        {'id': 'PRES-01', 'type': 'pressure', 'location': 'Hydraulic System', 'unit': 'bar'},
        {'id': 'VIB-01', 'type': 'vibration', 'location': 'Motor Assembly', 'unit': 'mm/s'},
        {'id': 'FLOW-01', 'type': 'flow', 'location': 'Cooling System', 'unit': 'L/min'},
    ]
    
    readings = []
    base_time = datetime.now(timezone.utc) - timedelta(hours=8)
    
    for i in range(count):
        timestamp = base_time + timedelta(minutes=random.randint(0, 480))  # Last 8 hours
        sensor = random.choice(sensors)
        
        # Generate realistic sensor values
        if sensor['type'] == 'temperature':
            value = random.uniform(20, 80)
        elif sensor['type'] == 'humidity':
            value = random.uniform(30, 90)
        elif sensor['type'] == 'pressure':
            value = random.uniform(1, 15)
        elif sensor['type'] == 'vibration':
            value = random.uniform(0.1, 8.0)
        elif sensor['type'] == 'flow':
            value = random.uniform(10, 100)
        else:
            value = random.uniform(1, 100)
        
        reading = {
            'timestamp': timestamp,
            'sensor_id': sensor['id'],
            'sensor_type': sensor['type'],
            'location': sensor['location'],
            'value': round(value, 2),
            'unit': sensor['unit'],
            'status': random.choice(['normal', 'warning', 'critical']),
            'calibration_date': datetime.now(timezone.utc) - timedelta(days=random.randint(1, 365)),
            'metadata': {
                'accuracy': random.uniform(0.95, 0.99),
                'resolution': random.uniform(0.1, 1.0),
                'range_min': 0,
                'range_max': 100
            }
        }
        
        readings.append(reading)
    
    db.sensor_readings.insert_many(readings)
    print(f"✅ Inserted {len(readings)} sensor reading entries")

def seed_alerts(db, count=100):
    """Seed alerts collection"""
    print(f"🚨 Seeding {count} alert entries...")
    
    alert_types = [
        'temperature_high', 'pressure_low', 'vibration_anomaly', 'system_overload',
        'maintenance_due', 'sensor_failure', 'network_timeout', 'disk_full',
        'memory_leak', 'authentication_failure', 'backup_failed', 'configuration_error'
    ]
    
    severities = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
    statuses = ['active', 'acknowledged', 'resolved', 'dismissed']
    
    alerts = []
    base_time = datetime.now(timezone.utc) - timedelta(hours=48)
    
    for i in range(count):
        timestamp = base_time + timedelta(minutes=random.randint(0, 2880))  # Last 48 hours
        alert_type = random.choice(alert_types)
        severity = random.choice(severities)
        status = random.choice(statuses)
        
        alert = {
            'timestamp': timestamp,
            'alert_type': alert_type,
            'severity': severity,
            'status': status,
            'machine_id': random.choice(['1225-3', '4000-E', '4000-W', '6000-W', 'VMBK']),
            'message': f'{alert_type.replace("_", " ").title()} detected on system',
            'description': f'Automated alert triggered for {alert_type}',
            'source': random.choice(['monitoring_system', 'machine_controller', 'sensor_network']),
            'acknowledged_by': random.choice(['operator1', 'technician2', 'supervisor3']) if status in ['acknowledged', 'resolved'] else None,
            'acknowledged_at': timestamp + timedelta(minutes=random.randint(5, 60)) if status in ['acknowledged', 'resolved'] else None,
            'resolved_at': timestamp + timedelta(hours=random.randint(1, 24)) if status == 'resolved' else None,
            'impact': {
                'production_affected': random.choice([True, False]),
                'safety_concern': severity in ['HIGH', 'CRITICAL'],
                'estimated_downtime': random.randint(0, 240) if severity in ['HIGH', 'CRITICAL'] else 0
            }
        }
        
        alerts.append(alert)
    
    db.alerts.insert_many(alerts)
    print(f"✅ Inserted {len(alerts)} alert entries")

def seed_maintenance_logs(db, count=80):
    """Seed maintenance logs collection"""
    print(f"🔧 Seeding {count} maintenance log entries...")
    
    maintenance_types = [
        'preventive', 'corrective', 'predictive', 'emergency', 'routine', 'calibration'
    ]
    
    statuses = ['scheduled', 'in_progress', 'completed', 'cancelled', 'deferred']
    technicians = ['Tech-001', 'Tech-002', 'Tech-003', 'Specialist-A', 'Specialist-B']
    
    logs = []
    base_time = datetime.now(timezone.utc) - timedelta(days=30)
    
    for i in range(count):
        timestamp = base_time + timedelta(days=random.randint(0, 30))
        maintenance_type = random.choice(maintenance_types)
        status = random.choice(statuses)
        
        log = {
            'timestamp': timestamp,
            'machine_id': random.choice(['1225-3', '4000-E', '4000-W', '6000-W', 'VMBK', 'STEEL123']),
            'maintenance_type': maintenance_type,
            'status': status,
            'technician': random.choice(technicians),
            'duration_minutes': random.randint(30, 480) if status == 'completed' else None,
            'description': f'{maintenance_type.title()} maintenance performed',
            'parts_replaced': [
                f'Part-{random.randint(1000, 9999)}' for _ in range(random.randint(0, 3))
            ],
            'cost': random.uniform(100, 5000) if status == 'completed' else None,
            'next_scheduled': timestamp + timedelta(days=random.randint(30, 90)),
            'priority': random.choice(['low', 'medium', 'high', 'urgent']),
            'work_order': f'WO-{random.randint(10000, 99999)}',
            'notes': 'Maintenance completed according to schedule and procedures'
        }
        
        logs.append(log)
    
    db.maintenance_logs.insert_many(logs)
    print(f"✅ Inserted {len(logs)} maintenance log entries")

def seed_audit_logs(db, count=150):
    """Seed audit logs collection"""
    print(f"📋 Seeding {count} audit log entries...")
    
    actions = [
        'user_login', 'user_logout', 'config_change', 'data_export', 'report_generated',
        'backup_created', 'system_restart', 'permission_changed', 'file_uploaded',
        'database_query', 'alert_acknowledged', 'maintenance_scheduled'
    ]
    
    users = ['admin', 'operator1', 'operator2', 'technician1', 'supervisor1', 'manager1']
    
    logs = []
    base_time = datetime.now(timezone.utc) - timedelta(days=7)
    
    for i in range(count):
        timestamp = base_time + timedelta(minutes=random.randint(0, 10080))  # Last 7 days
        action = random.choice(actions)
        user = random.choice(users)
        
        log = {
            'timestamp': timestamp,
            'user': user,
            'action': action,
            'resource': random.choice(['machine_config', 'user_account', 'system_settings', 'reports']),
            'ip_address': f'192.168.1.{random.randint(100, 200)}',
            'user_agent': 'APMS-WebClient/1.0',
            'session_id': f'session_{random.randint(100000, 999999)}',
            'success': random.choice([True, True, True, False]),  # Mostly successful
            'details': {
                'method': random.choice(['GET', 'POST', 'PUT', 'DELETE']),
                'endpoint': f'/api/v1/{action.split("_")[0]}',
                'response_code': random.choice([200, 201, 400, 401, 403, 404, 500]),
                'response_time_ms': random.randint(10, 2000)
            }
        }
        
        logs.append(log)
    
    db.audit_logs.insert_many(logs)
    print(f"✅ Inserted {len(logs)} audit log entries")

def main():
    """Main seeder function"""
    print("🌟 APMS Studio Lite - MongoDB Data Seeder")
    print("=" * 50)
    
    if not wait_for_mongodb():
        print("❌ MongoDB not ready. Exiting.")
        return 1
    
    try:
        # Connect to MongoDB
        client = MongoClient('mongodb://admin:mongopass@mongodb:27017/')
        db = client.apms_logs
        
        print("🗄️ Connected to MongoDB database: apms_logs")
        
        # Clear existing data (optional for fresh start)
        print("🧹 Clearing existing collections...")
        for collection in ['machine_logs', 'system_logs', 'performance_logs', 
                          'sensor_readings', 'alerts', 'maintenance_logs', 'audit_logs']:
            db[collection].delete_many({})
        
        # Seed all collections
        seed_machine_logs(db, 500)
        seed_system_logs(db, 300)
        seed_performance_logs(db, 400)
        seed_sensor_readings(db, 600)
        seed_alerts(db, 100)
        seed_maintenance_logs(db, 80)
        seed_audit_logs(db, 150)
        
        # Print collection stats
        print("\n📊 Final Collection Statistics:")
        for collection_name in db.list_collection_names():
            count = db[collection_name].count_documents({})
            print(f"  {collection_name}: {count} documents")
        
        client.close()
        print("\n🎉 MongoDB seeding completed successfully!")
        print("📊 MongoDB dashboard is now ready with comprehensive sample data")
        return 0
        
    except Exception as e:
        print(f"❌ Error during MongoDB seeding: {e}")
        return 1

if __name__ == "__main__":
    exit(main())