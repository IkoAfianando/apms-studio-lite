// MongoDB initialization script for APMS Studio Lite
db = db.getSiblingDB('apms_logs');

// Create collections for APMS data
db.createCollection('machine_logs');
db.createCollection('system_logs');
db.createCollection('performance_logs');
db.createCollection('audit_logs');
db.createCollection('sensor_readings');
db.createCollection('alerts');
db.createCollection('maintenance_logs');

// Create indexes for better query performance
db.machine_logs.createIndex({ "timestamp": 1 });
db.machine_logs.createIndex({ "machine_id": 1, "timestamp": 1 });
db.machine_logs.createIndex({ "level": 1 });

db.system_logs.createIndex({ "timestamp": 1 });
db.system_logs.createIndex({ "service": 1, "timestamp": 1 });

db.performance_logs.createIndex({ "timestamp": 1 });
db.performance_logs.createIndex({ "metric_name": 1, "timestamp": 1 });

db.sensor_readings.createIndex({ "timestamp": 1 });
db.sensor_readings.createIndex({ "sensor_id": 1, "timestamp": 1 });
db.sensor_readings.createIndex({ "location": 1, "timestamp": 1 });

db.alerts.createIndex({ "timestamp": 1 });
db.alerts.createIndex({ "severity": 1, "timestamp": 1 });
db.alerts.createIndex({ "status": 1 });

db.maintenance_logs.createIndex({ "timestamp": 1 });
db.maintenance_logs.createIndex({ "machine_id": 1, "timestamp": 1 });

// Create user for APMS application
db.createUser({
  user: "apms_user",
  pwd: "apmspass",
  roles: [
    {
      role: "readWrite",
      db: "apms_logs"
    }
  ]
});

print("MongoDB APMS database initialized successfully!");