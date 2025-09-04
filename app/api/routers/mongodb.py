"""
MongoDB API endpoints for APMS Studio Lite
Provides REST API access to MongoDB collections for Grafana integration
"""

from fastapi import APIRouter, HTTPException, Query
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Dict, Any
import os
import pymongo
from pymongo import MongoClient
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/mongodb", tags=["mongodb"])

# MongoDB connection settings
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://admin:mongopass@mongodb:27017/apms_logs?authSource=admin")
DATABASE_NAME = "apms_logs"

def get_mongodb_client():
    """Get MongoDB client connection"""
    try:
        client = MongoClient(MONGODB_URL)
        # Test connection
        client.admin.command('ping')
        return client
    except Exception as e:
        logger.error(f"MongoDB connection error: {e}")
        raise HTTPException(status_code=500, detail="MongoDB connection failed")

@router.get("/health")
async def mongodb_health():
    """Check MongoDB connection health"""
    try:
        client = get_mongodb_client()
        db = client[DATABASE_NAME]
        stats = db.command("dbstats")
        client.close()
        
        return {
            "status": "healthy",
            "database": DATABASE_NAME,
            "collections": stats.get("collections", 0),
            "objects": stats.get("objects", 0),
            "dataSize": stats.get("dataSize", 0)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/collections")
async def get_collections():
    """List all collections with document counts"""
    try:
        client = get_mongodb_client()
        db = client[DATABASE_NAME]
        
        collections = []
        for collection_name in db.list_collection_names():
            count = db[collection_name].count_documents({})
            collections.append({
                "name": collection_name,
                "count": count
            })
        
        client.close()
        return {"collections": collections}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/machine-logs")
async def get_machine_logs(
    limit: int = Query(100, description="Number of logs to return"),
    level: Optional[str] = Query(None, description="Filter by log level"),
    machine_id: Optional[str] = Query(None, description="Filter by machine ID"),
    hours_back: int = Query(24, description="Hours to look back")
):
    """Get machine logs with optional filtering"""
    try:
        client = get_mongodb_client()
        db = client[DATABASE_NAME]
        collection = db.machine_logs
        
        # Build query
        query = {}
        if level:
            query["level"] = level
        if machine_id:
            query["machine_id"] = machine_id
        
        # Time filter
        if hours_back:
            start_time = datetime.now(timezone.utc) - timedelta(hours=hours_back)
            query["timestamp"] = {"$gte": start_time}
        
        # Execute query
        logs = list(collection.find(query).sort("timestamp", -1).limit(limit))
        
        # Convert ObjectId to string for JSON serialization
        for log in logs:
            log["_id"] = str(log["_id"])
            if isinstance(log.get("timestamp"), datetime):
                log["timestamp"] = log["timestamp"].isoformat()
        
        client.close()
        return {"logs": logs, "count": len(logs)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/machine-logs/summary")
async def get_machine_logs_summary():
    """Get machine logs summary by level and machine"""
    try:
        client = get_mongodb_client()
        db = client[DATABASE_NAME]
        collection = db.machine_logs
        
        # Aggregate by level
        level_summary = list(collection.aggregate([
            {"$group": {"_id": "$level", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]))
        
        # Aggregate by machine
        machine_summary = list(collection.aggregate([
            {"$group": {"_id": "$machine_id", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]))
        
        client.close()
        return {
            "by_level": level_summary,
            "by_machine": machine_summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts")
async def get_alerts(
    limit: int = Query(50, description="Number of alerts to return"),
    severity: Optional[str] = Query(None, description="Filter by severity"),
    status: Optional[str] = Query(None, description="Filter by status"),
    hours_back: int = Query(48, description="Hours to look back")
):
    """Get alerts with optional filtering"""
    try:
        client = get_mongodb_client()
        db = client[DATABASE_NAME]
        collection = db.alerts
        
        # Build query
        query = {}
        if severity:
            query["severity"] = severity
        if status:
            query["status"] = status
        
        # Time filter
        if hours_back:
            start_time = datetime.now(timezone.utc) - timedelta(hours=hours_back)
            query["timestamp"] = {"$gte": start_time}
        
        # Execute query
        alerts = list(collection.find(query).sort("timestamp", -1).limit(limit))
        
        # Convert ObjectId to string and format dates
        for alert in alerts:
            alert["_id"] = str(alert["_id"])
            if isinstance(alert.get("timestamp"), datetime):
                alert["timestamp"] = alert["timestamp"].isoformat()
        
        client.close()
        return {"alerts": alerts, "count": len(alerts)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts/summary")
async def get_alerts_summary():
    """Get alerts summary by severity and status"""
    try:
        client = get_mongodb_client()
        db = client[DATABASE_NAME]
        collection = db.alerts
        
        # Aggregate by severity
        severity_summary = list(collection.aggregate([
            {"$group": {"_id": "$severity", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]))
        
        # Aggregate by status
        status_summary = list(collection.aggregate([
            {"$group": {"_id": "$status", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]))
        
        client.close()
        return {
            "by_severity": severity_summary,
            "by_status": status_summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sensor-readings")
async def get_sensor_readings(
    limit: int = Query(200, description="Number of readings to return"),
    sensor_type: Optional[str] = Query(None, description="Filter by sensor type"),
    sensor_id: Optional[str] = Query(None, description="Filter by sensor ID"),
    hours_back: int = Query(8, description="Hours to look back")
):
    """Get sensor readings with optional filtering"""
    try:
        client = get_mongodb_client()
        db = client[DATABASE_NAME]
        collection = db.sensor_readings
        
        # Build query
        query = {}
        if sensor_type:
            query["sensor_type"] = sensor_type
        if sensor_id:
            query["sensor_id"] = sensor_id
        
        # Time filter
        if hours_back:
            start_time = datetime.now(timezone.utc) - timedelta(hours=hours_back)
            query["timestamp"] = {"$gte": start_time}
        
        # Execute query
        readings = list(collection.find(query).sort("timestamp", -1).limit(limit))
        
        # Convert ObjectId to string and format dates
        for reading in readings:
            reading["_id"] = str(reading["_id"])
            if isinstance(reading.get("timestamp"), datetime):
                reading["timestamp"] = reading["timestamp"].isoformat()
        
        client.close()
        return {"readings": readings, "count": len(readings)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/maintenance-logs")
async def get_maintenance_logs(
    limit: int = Query(50, description="Number of logs to return"),
    status: Optional[str] = Query(None, description="Filter by status"),
    machine_id: Optional[str] = Query(None, description="Filter by machine ID"),
    days_back: int = Query(30, description="Days to look back")
):
    """Get maintenance logs with optional filtering"""
    try:
        client = get_mongodb_client()
        db = client[DATABASE_NAME]
        collection = db.maintenance_logs
        
        # Build query
        query = {}
        if status:
            query["status"] = status
        if machine_id:
            query["machine_id"] = machine_id
        
        # Time filter
        if days_back:
            start_time = datetime.now(timezone.utc) - timedelta(days=days_back)
            query["timestamp"] = {"$gte": start_time}
        
        # Execute query
        logs = list(collection.find(query).sort("timestamp", -1).limit(limit))
        
        # Convert ObjectId to string and format dates
        for log in logs:
            log["_id"] = str(log["_id"])
            if isinstance(log.get("timestamp"), datetime):
                log["timestamp"] = log["timestamp"].isoformat()
        
        client.close()
        return {"logs": logs, "count": len(logs)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/grafana-health")
async def grafana_health_check():
    """Simple health check endpoint for Grafana JSON datasource"""
    return {"status": "ok", "message": "MongoDB API is working"}

@router.get("/stats")
async def get_mongodb_stats():
    """Get comprehensive MongoDB statistics"""
    try:
        client = get_mongodb_client()
        db = client[DATABASE_NAME]
        
        # Get database stats
        db_stats = db.command("dbstats")
        
        # Get collection counts
        collection_stats = {}
        for collection_name in db.list_collection_names():
            collection_stats[collection_name] = db[collection_name].count_documents({})
        
        # Get recent activity (last 24h)
        recent_cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
        recent_activity = {
            "machine_logs": db.machine_logs.count_documents({"timestamp": {"$gte": recent_cutoff}}),
            "alerts": db.alerts.count_documents({"timestamp": {"$gte": recent_cutoff}}),
            "sensor_readings": db.sensor_readings.count_documents({"timestamp": {"$gte": recent_cutoff}}),
        }
        
        client.close()
        return {
            "database_stats": {
                "name": DATABASE_NAME,
                "collections": db_stats.get("collections", 0),
                "objects": db_stats.get("objects", 0),
                "dataSize": db_stats.get("dataSize", 0),
                "indexSize": db_stats.get("indexSize", 0)
            },
            "collection_counts": collection_stats,
            "recent_activity_24h": recent_activity
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))