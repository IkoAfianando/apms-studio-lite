#!/usr/bin/env python3
"""
APMS Studio Lite - Enhanced Machine Data Seeder
Seeds comprehensive machine view data including performance metrics, environmental sensors,
material inventory, AI analysis, alerts, and production orders.
"""

import random
import psycopg2
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
import os

load_dotenv()
PG_DSN = os.getenv("PG_DSN", "dbname=apms user=apms password=pgpass host=postgres")

def seed_machine_timers():
    """Seed machine timer data for all machines"""
    print("🔧 Seeding machine timers data...")
    
    machines_data = [
        # Radial Press & Variant
        {"machine_id": "1225-3", "name": "1225-3", "type": "Radial Press", "stock": "60x8CL4T&GRCPJack&Bore"},
        {"machine_id": "Forkilft 1", "name": "Forkilft 1", "type": "Radial Press", "stock": "54x8CL5T&GRCP"},
        {"machine_id": "4000-E", "name": "4000-E", "type": "Variant", "stock": "SPECIALLessThanBoxCulvert5x4"},
        {"machine_id": "4000-W", "name": "4000-W", "type": "Variant", "stock": "SPECIALLessThanBoxCulvert6x5"},
        {"machine_id": "6000-W", "name": "6000-W", "type": "Variant", "stock": "SPECIALLessThanBoxCulvert6x3"},
        {"machine_id": "6000-E", "name": "6000-E", "type": "Variant", "stock": "SPECIALLessThanBoxCulvert6x4"},
        
        # Wire Cage (MBK)
        {"machine_id": "VMBK", "name": "VMBK", "type": "Wire Cage", "stock": "MBKTEST"},
        
        # Exterior
        {"machine_id": "STEEL123", "name": "STEEL123", "type": "Exterior", "stock": ""},
        
        # Steel
        {"machine_id": "steel", "name": "steel", "type": "Steel", "stock": "test steel 4dec"},
        {"machine_id": "STEEL123", "name": "STEEL123", "type": "Steel", "stock": "test steel 123"},
        
        # Additional Performance Machines
        {"machine_id": "RP1625", "name": "RP1625", "type": "Radial Press", "stock": ""},
        {"machine_id": "RP1225", "name": "RP1225", "type": "Radial Press", "stock": ""},
        {"machine_id": "RP1222-1", "name": "RP1222-1", "type": "Radial Press", "stock": ""},
        {"machine_id": "RP1223-2", "name": "RP1223-2", "type": "Radial Press", "stock": ""},
        {"machine_id": "RP1223-1", "name": "RP1223-1", "type": "Radial Press", "stock": ""},
    ]
    
    sites = ["Gunter", "Seguin", "Conroe"]
    edges = ["edge01", "edge02", "edge03", "edge04"]
    operators = ["James Smith", "Maria Garcia", "John Doe", "Sarah Wilson", "Mike Johnson"]
    statuses = ["Running", "Idle", "Maintenance", "Stopped"]
    vibration_levels = ["Low", "Normal", "High"]
    quality_ratings = ["High", "Medium", "Low", "N/A"]
    
    conn = psycopg2.connect(PG_DSN)
    conn.autocommit = True
    cur = conn.cursor()
    
    for machine in machines_data:
        for i in range(24):  # Last 24 hours of data
            ts = datetime.now(timezone.utc) - timedelta(hours=i)
            site_id = random.choice(sites)
            edge_id = random.choice(edges)
            
            # Realistic production data based on machine status
            status = random.choice(statuses) if i < 20 else random.choice(["Running", "Idle"])
            
            if status == "Running":
                units = random.randint(50, 300)
                tons = round(random.uniform(10.0, 50.0), 3)
                units_per_hour = random.randint(100, 350)
                tons_per_hour = round(random.uniform(8.0, 45.0), 3)
                attainment = round(random.uniform(85.0, 98.0), 2)
                production_time = random.randint(3000, 7200)  # seconds
                loss_time = random.randint(0, 600)
                pulse_rate = random.randint(60, 85)
                temperature = round(random.uniform(45.0, 85.0), 2)
                vibration = random.choice(vibration_levels)
                quality = random.choice(["High", "Medium"])
            elif status == "Idle":
                units = 0
                tons = 0.0
                units_per_hour = 0.0
                tons_per_hour = 0.0
                attainment = 0.0
                production_time = 0
                loss_time = random.randint(300, 1800)
                pulse_rate = None
                temperature = round(random.uniform(20.0, 30.0), 2)  # Room temp
                vibration = "Normal"
                quality = "N/A"
            else:  # Maintenance or Stopped
                units = 0
                tons = 0.0
                units_per_hour = 0.0
                tons_per_hour = 0.0
                attainment = 0.0
                production_time = 0
                loss_time = random.randint(1800, 7200)
                pulse_rate = None
                temperature = round(random.uniform(20.0, 35.0), 2)
                vibration = "N/A" if status == "Maintenance" else random.choice(vibration_levels)
                quality = "Low" if status == "Stopped" else "N/A"
            
            cur.execute("""
                INSERT INTO machine_timers 
                (ts, site_id, edge_id, machine_id, machine_name, machine_type, status, operator,
                 units_produced, tons_produced, units_per_hour, tons_per_hour, attainment_pct,
                 production_time_seconds, loss_time_seconds, total_hours,
                 pulse_rate, temperature_c, vibration_level, quality_rating,
                 health_score_pct, last_maintenance_date, next_maintenance_date,
                 current_stock, stock_condition)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                ts, site_id, edge_id, machine["machine_id"], machine["name"], machine["type"], 
                status, random.choice(operators),
                units, tons, units_per_hour, tons_per_hour, attainment,
                production_time, loss_time, random.randint(3000, 3500),
                pulse_rate, temperature, vibration, quality,
                round(random.uniform(40.0, 95.0), 2),  # health score
                (datetime.now() - timedelta(days=random.randint(1, 30))).date(),
                (datetime.now() + timedelta(days=random.randint(1, 90))).date(),
                machine["stock"], random.choice(["OK", "Low", "Compromised"])
            ))
    
    cur.close()
    conn.close()

def seed_environmental_sensors():
    """Seed environmental sensor data"""
    print("🌡️ Seeding environmental sensors data...")
    
    sensors_data = [
        {"sensor_id": "HUM-01", "name": "Pipe and Box Humidity", "type": "HUM", "location": "Pipe and Box"},
        {"sensor_id": "HUM-07", "name": "Precast Humidity", "type": "HUM", "location": "Precast"},
        {"sensor_id": "HUM-12", "name": "Exterior Humidity", "type": "HUM", "location": "Exterior"},
        {"sensor_id": "HUM-19", "name": "Steel Humidity", "type": "HUM", "location": "Steel"},
        {"sensor_id": "TEMP-01", "name": "Batch Temperature", "type": "TEMP", "location": "Batch"},
        {"sensor_id": "WEATHER-01", "name": "Site Weather", "type": "WEATHER", "location": "Exterior"},
    ]
    
    sites = ["Gunter", "Seguin", "Conroe"]
    moisture_conditions = ["Optimal", "Humid", "Dry"]
    weather_conditions = ["Clear", "Cloudy", "Rain", "Snow"]
    
    conn = psycopg2.connect(PG_DSN)
    conn.autocommit = True
    cur = conn.cursor()
    
    for sensor in sensors_data:
        for i in range(48):  # Last 48 hours, every 30 minutes
            ts = datetime.now(timezone.utc) - timedelta(minutes=i*30)
            site_id = random.choice(sites)
            
            # Generate realistic sensor data
            if sensor["type"] == "HUM":
                humidity = round(random.uniform(40.0, 80.0), 1)
                dew_point = round(random.uniform(16.0, 22.0), 1)
                moisture_cond = "Optimal" if 50 <= humidity <= 60 else ("Humid" if humidity > 60 else "Dry")
                
                cur.execute("""
                    INSERT INTO environmental_sensors 
                    (ts, site_id, sensor_id, sensor_name, sensor_type, location,
                     humidity_pct, dew_point_c, moisture_condition, last_updated, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    ts, site_id, sensor["sensor_id"], sensor["name"], sensor["type"], sensor["location"],
                    humidity, dew_point, moisture_cond, ts, "active"
                ))
                
            elif sensor["type"] == "TEMP":
                temp = round(random.uniform(18.0, 28.0), 1)  # °C
                temp_f = round(temp * 9/5 + 32, 1)  # Convert to °F for batch temp
                min_temp = round(random.uniform(15.0, 20.0), 1)
                max_temp = round(random.uniform(25.0, 35.0), 1)
                
                cur.execute("""
                    INSERT INTO environmental_sensors 
                    (ts, site_id, sensor_id, sensor_name, sensor_type, location,
                     temperature_c, min_temp_c, max_temp_c, last_updated, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    ts, site_id, sensor["sensor_id"], sensor["name"], sensor["type"], sensor["location"],
                    temp_f, min_temp, max_temp, ts, "active"  # Using temp_f for batch temperature
                ))
                
            elif sensor["type"] == "WEATHER":
                rain_snow = round(random.uniform(0.0, 15.0), 1) if random.random() < 0.3 else 0.0
                weather_cond = random.choice(weather_conditions)
                
                cur.execute("""
                    INSERT INTO environmental_sensors 
                    (ts, site_id, sensor_id, sensor_name, sensor_type, location,
                     weather_condition, rain_snow_pct, last_updated, status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    ts, site_id, sensor["sensor_id"], sensor["name"], sensor["type"], sensor["location"],
                    weather_cond, rain_snow, ts, "active"
                ))
    
    cur.close()
    conn.close()

def seed_material_inventory():
    """Seed material inventory data"""
    print("📦 Seeding material inventory data...")
    
    materials_data = [
        # Gunter materials from the data provided
        {"code": "SPECIALLessThanBoxCulvert5x4", "name": "Special Box Culvert 5x4", "type": "BoxCulvert", "stock": 1240, "unit": "pcs", "condition": "OK", "aging": 14, "reorder": 800},
        {"code": "60x8CL4T&GRCPJack&Bore", "name": "60x8 CL4 T&G RCP Jack&Bore", "type": "RCP", "stock": 38, "unit": "tons", "condition": "Compromised", "aging": 42, "reorder": 30},
        {"code": "SPECIALLessThanBoxCulvert6x5", "name": "Special Box Culvert 6x5", "type": "BoxCulvert", "stock": 610, "unit": "pcs", "condition": "OK", "aging": 9, "reorder": 500},
        {"code": "SPECIALLessThanBoxCulvert6x3", "name": "Special Box Culvert 6x3", "type": "BoxCulvert", "stock": 18, "unit": "drums", "condition": "Low", "aging": 65, "reorder": 20},
        
        # Additional Gunter materials
        {"code": "10x10x5C1577BoxCulvert>2", "name": "10x10x5 C1577 Box Culvert", "type": "BoxCulvert", "stock": 1100, "unit": "pcs", "condition": "OK", "aging": 20, "reorder": 900},
        {"code": "10x10x6.75C1577BoxCulvert>2", "name": "10x10x6.75 C1577 Box Culvert", "type": "BoxCulvert", "stock": 60, "unit": "tons", "condition": "Low", "aging": 28, "reorder": 50},
        {"code": "10x5x4C1577BoxCulvert>2", "name": "10x5x4 C1577 Box Culvert", "type": "BoxCulvert", "stock": 950, "unit": "pcs", "condition": "Compromised", "aging": 6, "reorder": 800},
        {"code": "10x9x4C1577BoxCulvert>2", "name": "10x9x4 C1577 Box Culvert", "type": "BoxCulvert", "stock": 20, "unit": "drums", "condition": "OK", "aging": 55, "reorder": 10},
        
        # Machine-specific materials
        {"code": "54x8CL5T&GRCP", "name": "54x8 CL5 T&G RCP", "type": "RCP", "stock": 45, "unit": "tons", "condition": "OK", "aging": 12, "reorder": 30},
        {"code": "MBKTEST", "name": "MBK Test Material", "type": "Wire", "stock": 250, "unit": "pcs", "condition": "OK", "aging": 8, "reorder": 200},
        {"code": "test steel 4dec", "name": "Test Steel 4 Dec", "type": "Steel", "stock": 180, "unit": "tons", "condition": "OK", "aging": 25, "reorder": 150},
        {"code": "test steel 123", "name": "Test Steel 123", "type": "Steel", "stock": 95, "unit": "tons", "condition": "Low", "aging": 45, "reorder": 100},
    ]
    
    sites = ["Gunter", "Seguin", "Conroe"]
    suppliers = ["SteelCorp", "ConcreteMax", "MaterialsPro", "IndustrialSupply", "QualityMaterials"]
    locations = ["Warehouse A", "Warehouse B", "Outdoor Storage", "Indoor Storage"]
    
    conn = psycopg2.connect(PG_DSN)
    conn.autocommit = True
    cur = conn.cursor()
    
    for material in materials_data:
        for site in sites:
            # Vary stock levels by site
            stock_variance = random.uniform(0.7, 1.3)
            current_stock = int(material["stock"] * stock_variance)
            
            # Determine alert level
            alert_level = None
            if material["condition"] == "Compromised":
                alert_level = "Quality Risk"
            elif current_stock <= material["reorder"]:
                alert_level = "Reorder Soon"
            
            # Set inbound ETA if stock is low
            inbound_eta = None
            if current_stock <= material["reorder"] or material["condition"] == "Low":
                inbound_eta = datetime.now().date() + timedelta(days=random.randint(3, 14))
            
            cur.execute("""
                INSERT INTO material_inventory 
                (ts, site_id, material_code, material_name, material_type,
                 current_stock, stock_unit, condition, aging_days,
                 reorder_point, inbound_eta, alert_level,
                 supplier, location, cost_per_unit)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                datetime.now(timezone.utc), site, material["code"], material["name"], material["type"],
                current_stock, material["unit"], material["condition"], material["aging"],
                material["reorder"], inbound_eta, alert_level,
                random.choice(suppliers), random.choice(locations), 
                round(random.uniform(50.0, 500.0), 2)
            ))
    
    cur.close()
    conn.close()

def seed_ai_batch_analysis():
    """Seed AI batch analysis data"""
    print("🤖 Seeding AI batch analysis data...")
    
    conn = psycopg2.connect(PG_DSN)
    conn.autocommit = True
    cur = conn.cursor()
    
    # Generate batch analysis for last 24 hours
    for i in range(24):
        ts = datetime.now(timezone.utc) - timedelta(hours=i)
        batch_id = f"BATCH_{ts.strftime('%Y%m%d_%H')}"
        
        # Key metrics with realistic ranges
        moisture_pct = round(random.uniform(5.0, 8.0), 1)
        moisture_status = "Optimal" if 5.0 <= moisture_pct <= 7.0 else ("High" if moisture_pct > 7.0 else "Low")
        
        temperature_c = round(random.uniform(18.0, 28.0), 1)
        temp_status = "Optimal" if 20.0 <= temperature_c <= 25.0 else ("High" if temperature_c > 25.0 else "Low")
        
        supply_rate = round(random.uniform(90.0, 100.0), 1)
        supply_status = "Optimal" if supply_rate >= 95.0 else "Low"
        
        quality_variance = round(random.uniform(0.5, 3.0), 1)
        quality_status = "Optimal" if quality_variance <= 2.0 else "Poor"
        
        overall_score = round((
            (100 if moisture_status == "Optimal" else 70) +
            (100 if temp_status == "Optimal" else 70) +
            supply_rate +
            (100 if quality_status == "Optimal" else 60)
        ) / 4, 1)
        
        # Sample issues and actions
        detected_issues = []
        actions_taken = []
        
        if moisture_status != "Optimal":
            detected_issues.append({
                "type": "Inconsistent Moisture",
                "severity": "medium",
                "description": "Variations in sand moisture due to environmental exposure."
            })
            actions_taken.append({
                "action": "Installed moisture sensors",
                "timestamp": (ts - timedelta(hours=2)).isoformat(),
                "status": "Completed"
            })
        
        if temp_status != "Optimal":
            detected_issues.append({
                "type": "Cold Temperature Impact", 
                "severity": "high",
                "description": "Low temperatures slowing mixing, affecting concrete quality."
            })
            actions_taken.append({
                "action": "Insulated mixing chambers",
                "timestamp": (ts - timedelta(hours=4)).isoformat(),
                "status": "Completed"
            })
        
        cur.execute("""
            INSERT INTO ai_batch_analysis 
            (ts, site_id, batch_id, moisture_pct, moisture_status, temperature_c, temperature_status,
             supply_rate_pct, supply_status, quality_variance_pct, quality_status,
             overall_score, recommendations, detected_issues, actions_taken)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            ts, "Gunter", batch_id, moisture_pct, moisture_status, temperature_c, temp_status,
            supply_rate, supply_status, quality_variance, quality_status,
            overall_score, "Maintain current temperature and moisture levels",
            detected_issues, actions_taken
        ))
    
    cur.close()
    conn.close()

def seed_machine_tracker_events():
    """Seed machine tracker events"""
    print("📋 Seeding machine tracker events...")
    
    machines = ["1225-3", "VMBK", "STEEL123", "steel", "RP1625", "RP1225"]
    event_types = ["machine", "model", "maintenance", "alert"]
    
    machine_events = [
        "Machine Start", "Machine Stop", "Machine Error", "Machine Overheat", 
        "Machine under maintenance"
    ]
    model_events = [
        "Create unit", "Product went in", "Unit Created"
    ]
    maintenance_events = [
        "Scheduled maintenance", "Emergency repair", "Calibration", "Parts replacement"
    ]
    alert_events = [
        "Temperature warning", "Vibration alert", "Pressure anomaly", "Quality issue"
    ]
    
    severities = ["info", "warning", "error", "critical"]
    operators = ["James Smith", "Maria Garcia", "John Doe", "Sarah Wilson"]
    
    conn = psycopg2.connect(PG_DSN)
    conn.autocommit = True
    cur = conn.cursor()
    
    # Generate events for last 7 days
    for machine in machines:
        for day in range(7):
            base_date = datetime.now(timezone.utc) - timedelta(days=day)
            
            # Generate 5-15 events per machine per day
            num_events = random.randint(5, 15)
            for i in range(num_events):
                ts = base_date - timedelta(
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59)
                )
                
                event_type = random.choice(event_types)
                
                if event_type == "machine":
                    event_name = random.choice(machine_events)
                    severity = random.choice(["info", "warning", "error"])
                elif event_type == "model":
                    event_name = random.choice(model_events)
                    severity = "info"
                elif event_type == "maintenance":
                    event_name = random.choice(maintenance_events)
                    severity = random.choice(["info", "warning"])
                else:  # alert
                    event_name = random.choice(alert_events)
                    severity = random.choice(["warning", "error", "critical"])
                
                duration = random.randint(5, 180) if event_type in ["maintenance", "alert"] else None
                production_impact = event_type in ["machine", "maintenance", "alert"] and severity in ["error", "critical"]
                maintenance_req = event_type == "alert" and severity in ["error", "critical"]
                
                resolved_at = ts + timedelta(minutes=duration) if duration else None
                
                cur.execute("""
                    INSERT INTO machine_tracker_events 
                    (ts, site_id, machine_id, event_type, event_name, event_description,
                     severity, operator, duration_minutes, production_impact, maintenance_required,
                     resolved_at, resolution_notes)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    ts, "Gunter", machine, event_type, event_name, 
                    f"{event_name} on machine {machine}",
                    severity, random.choice(operators), duration, production_impact, maintenance_req,
                    resolved_at, f"Resolved by operator intervention" if resolved_at else None
                ))
    
    cur.close()
    conn.close()

def seed_performance_alerts():
    """Seed performance alerts and recommendations"""
    print("🚨 Seeding performance alerts...")
    
    alerts_data = [
        {"machine": "1223", "part": "Motor", "issue": "Overheating", "recommendation": "Immediate Check", "severity": "High", "timeline": "1 week"},
        {"machine": "Batch Plant", "part": "Gearbox", "issue": "Vibration", "recommendation": "Inspection", "severity": "Medium", "timeline": "2 weeks"},
        {"machine": "1625", "part": "Hydraulics", "issue": "Leak Detected", "recommendation": "Repair", "severity": "High", "timeline": "3 days"},
        {"machine": "1225", "part": "Controller", "issue": "Firmware Outdated", "recommendation": "Update", "severity": "Low", "timeline": "1 month"},
        {"machine": "1223", "part": "Electrical System", "issue": "Fluctuations Detected", "recommendation": "Monitor", "severity": "Low", "timeline": "1 month"},
        {"machine": "Batch Plant", "part": "Pump", "issue": "Efficiency Drop", "recommendation": "Evaluate", "severity": "Medium", "timeline": "2 months"},
        {"machine": "1625", "part": "Sensors", "issue": "Inconsistent Readings", "recommendation": "Calibrate", "severity": "Medium", "timeline": "3 weeks"},
    ]
    
    statuses = ["open", "in_progress", "resolved"]
    technicians = ["Tech01", "Tech02", "Tech03", "Maintenance Team"]
    
    conn = psycopg2.connect(PG_DSN)
    conn.autocommit = True
    cur = conn.cursor()
    
    for alert in alerts_data:
        status = random.choice(statuses)
        priority_score = {"High": 3, "Medium": 2, "Low": 1}[alert["severity"]]
        
        resolved_at = None
        resolution_notes = None
        if status == "resolved":
            resolved_at = datetime.now(timezone.utc) - timedelta(days=random.randint(1, 7))
            resolution_notes = f"{alert['recommendation']} completed successfully"
        
        cur.execute("""
            INSERT INTO performance_alerts 
            (ts, site_id, machine_id, machine_part, issue, recommendation, severity, timeline,
             status, assigned_to, priority_score, resolved_at, resolution_notes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            datetime.now(timezone.utc) - timedelta(days=random.randint(0, 3)),
            "Gunter", alert["machine"], alert["part"], alert["issue"], 
            alert["recommendation"], alert["severity"], alert["timeline"],
            status, random.choice(technicians), priority_score, resolved_at, resolution_notes
        ))
    
    cur.close()
    conn.close()

def seed_live_activity_log():
    """Seed live activity log data"""
    print("📊 Seeding live activity log...")
    
    log_entries = [
        {"level": "INFO", "event": "Machine started", "desc": "Machine RP1625 started operation."},
        {"level": "SUCCESS", "event": "Maintenance completed", "desc": "Routine maintenance completed for Machine RP1223-2."},
        {"level": "WARN", "event": "Temperature elevated", "desc": "Elevated temperature detected in Machine RP1225."},
        {"level": "ALERT", "event": "Vibration abnormal", "desc": "Vibration levels abnormal in Machine RP1223-1."},
        {"level": "INFO", "event": "Production target achieved", "desc": "Production target achieved for Machine RP1625."},
        {"level": "INFO", "event": "Maintenance scheduled", "desc": "Machine RP1222-1 scheduled for maintenance."},
        {"level": "INFO", "event": "Shift change", "desc": "Shift change completed. New operators onboard."},
        {"level": "WARN", "event": "Material supply delay", "desc": "Delay in material supply for Machine RP1225."},
        {"level": "SUCCESS", "event": "Calibration completed", "desc": "Calibration completed for Machine RP1223-2."},
        {"level": "ALERT", "event": "Machine stopped", "desc": "Machine RP1223-1 stopped unexpectedly."},
    ]
    
    machines = ["RP1625", "RP1225", "RP1222-1", "RP1223-2", "RP1223-1"]
    operators = ["James Smith", "Maria Garcia", "John Doe", "Sarah Wilson"]
    shifts = ["Morning", "Afternoon", "Night"]
    components = ["Motor", "Controller", "Hydraulics", "Sensors", "System"]
    
    conn = psycopg2.connect(PG_DSN)
    conn.autocommit = True
    cur = conn.cursor()
    
    # Generate logs for last 24 hours
    for i in range(100):  # 100 log entries
        ts = datetime.now(timezone.utc) - timedelta(minutes=i*15)  # Every 15 minutes
        log_entry = random.choice(log_entries)
        machine = random.choice(machines) if random.random() > 0.3 else None
        
        # Context based on log level
        temperature = None
        vibration = None
        production_rate = None
        
        if log_entry["level"] in ["WARN", "ALERT"]:
            temperature = round(random.uniform(70.0, 95.0), 2)  # Higher temps for warnings
            vibration = random.choice(["High", "Normal"]) 
            production_rate = round(random.uniform(50.0, 85.0), 2)  # Lower production
        elif machine:
            temperature = round(random.uniform(45.0, 70.0), 2)  # Normal temps
            vibration = random.choice(["Low", "Normal"])
            production_rate = round(random.uniform(85.0, 98.0), 2)  # Normal production
        
        cur.execute("""
            INSERT INTO live_activity_log 
            (ts, site_id, machine_id, log_level, event_name, event_description,
             shift_info, operator, system_component, temperature_c, vibration_level, production_rate,
             acknowledged, acknowledged_by, acknowledged_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            ts, "Gunter", machine, log_entry["level"], log_entry["event"], log_entry["desc"],
            random.choice(shifts), random.choice(operators), random.choice(components),
            temperature, vibration, production_rate,
            random.random() > 0.3,  # 70% acknowledged
            random.choice(operators) if random.random() > 0.5 else None,
            ts + timedelta(minutes=random.randint(5, 60)) if random.random() > 0.5 else None
        ))
    
    cur.close()
    conn.close()

def seed_production_orders():
    """Seed production orders data"""
    print("🏭 Seeding production orders...")
    
    order_types = ["Carbon", "Rubber", "Pipe", "Granite"]
    statuses = ["pending", "in_progress", "completed"]
    priorities = ["low", "normal", "high", "critical"]
    
    conn = psycopg2.connect(PG_DSN)
    conn.autocommit = True
    cur = conn.cursor()
    
    # Generate 20 production orders
    for i in range(20):
        order_id = f"ORD-{datetime.now().strftime('%Y%m')}-{i+1:04d}"
        order_type = random.choice(order_types)
        total_qty = random.randint(10, 30)
        
        status = random.choice(statuses)
        if status == "in_progress":
            in_progress_qty = random.randint(1, total_qty-1)
            completed_qty = random.randint(0, total_qty - in_progress_qty)
        elif status == "completed":
            in_progress_qty = 0
            completed_qty = total_qty
        else:  # pending
            in_progress_qty = 0
            completed_qty = 0
        
        start_date = datetime.now(timezone.utc) - timedelta(days=random.randint(0, 10))
        target_completion = start_date + timedelta(days=random.randint(5, 20))
        actual_completion = target_completion if status == "completed" else None
        
        cur.execute("""
            INSERT INTO production_orders 
            (ts, site_id, order_id, order_type, total_quantity, in_progress_quantity, completed_quantity,
             start_date, target_completion_date, actual_completion_date, status, priority, assigned_machines,
             quality_requirements, special_instructions)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            start_date, "Gunter", order_id, order_type, total_qty, in_progress_qty, completed_qty,
            start_date, target_completion, actual_completion, status, random.choice(priorities),
            ["RP1625", "RP1225"],  # assigned machines
            {"defect_rate_max": 0.02, "quality_score_min": 95},  # quality requirements
            f"Special handling required for {order_type} production"
        ))
    
    cur.close()
    conn.close()

def seed_machine_quality_metrics():
    """Seed detailed machine quality metrics"""
    print("📊 Seeding machine quality metrics...")
    
    machines = ["RP1625", "RP1225", "RP1222-1", "RP1223-2", "RP1223-1"]
    
    conn = psycopg2.connect(PG_DSN)
    conn.autocommit = True
    cur = conn.cursor()
    
    # Generate quality metrics for last 48 hours
    for machine in machines:
        for i in range(48):  # Every hour for 48 hours
            ts = datetime.now(timezone.utc) - timedelta(hours=i)
            
            # Realistic quality metrics based on machine performance data
            defect_rate = round(random.uniform(0.0, 0.05), 4)  # 0-0.05%
            error_count = round(random.uniform(0.0, 2.0), 2)   # 0-2 errors per hour
            scrap_rate = round(random.uniform(0.0, 0.03), 4)   # 0-0.03%
            
            # Performance indicators matching the provided data
            accuracy = round(random.uniform(48.0, 55.0), 2)    # 48-55% range like "51.49%"
            processing_time = round(random.uniform(120.0, 150.0), 2)  # 120-150ms like "137.15 ms"
            frame_rate = round(random.uniform(25.0, 32.0), 2)  # 25-32 FPS like "28.68 FPS"
            
            # Temperature metrics (matching batch temp data)
            batch_temp_f = round(random.uniform(60.0, 70.0), 1)  # 60-70°F like "64.4°F"
            temp_variance = round(random.uniform(15.0, 35.0), 0)  # +15% to +35% like "+24%"
            
            # Overall scores
            quality_score = round(random.uniform(85.0, 98.0), 2)
            performance_index = round(random.uniform(80.0, 95.0), 2)
            reliability_score = round(random.uniform(75.0, 92.0), 2)
            
            cur.execute("""
                INSERT INTO machine_quality_metrics 
                (ts, site_id, machine_id, defect_rate_pct, error_count_per_hour, scrap_rate_pct,
                 accuracy_pct, processing_time_ms, frame_rate_fps, batch_temp_f, temp_variance_from_ideal_pct,
                 quality_score, performance_index, reliability_score)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                ts, "Gunter", machine, defect_rate, error_count, scrap_rate,
                accuracy, processing_time, frame_rate, batch_temp_f, temp_variance,
                quality_score, performance_index, reliability_score
            ))
    
    cur.close()
    conn.close()

def main():
    """Main seeder function for enhanced machine metrics"""
    print("🌟 APMS Studio Lite - Enhanced Machine Data Seeder")
    print("=" * 60)
    
    try:
        seed_machine_timers()
        seed_environmental_sensors() 
        seed_material_inventory()
        seed_ai_batch_analysis()
        seed_machine_tracker_events()
        seed_performance_alerts()
        seed_live_activity_log()
        seed_production_orders()
        seed_machine_quality_metrics()
        
        print("\n🎉 Enhanced machine data seeding completed successfully!")
        print("📊 All APMS Machine View features are now populated with realistic data")
        return 0
        
    except Exception as e:
        print(f"❌ Error during enhanced seeding: {e}")
        return 1

if __name__ == "__main__":
    exit(main())