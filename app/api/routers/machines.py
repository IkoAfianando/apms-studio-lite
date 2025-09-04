from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional, List
import json
import time
from datetime import datetime, timezone

from app.db.database import get_db
from app.db import models, schemas


router = APIRouter(prefix="/machines", tags=["machines"])


@router.get("/", response_model=list[schemas.MachineOut])
def list_machines(db: Session = Depends(get_db)):
    return db.query(models.Machine).all()


@router.post("/", response_model=schemas.MachineOut)
def create_machine(payload: schemas.MachineCreate, db: Session = Depends(get_db)):
    m = models.Machine(**payload.dict())
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


@router.get("/{machine_id}", response_model=schemas.MachineOut)
def get_machine(machine_id: int, db: Session = Depends(get_db)):
    machine = db.query(models.Machine).filter(models.Machine.id == machine_id).first()
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    return machine


@router.get("/{machine_id}/metrics")
def get_machine_metrics(
    machine_id: int,
    hours: Optional[int] = 24,
    metric_name: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get detailed metrics for a specific machine"""
    # This would query the metrics_raw table for machine-specific data
    # For now, return a placeholder response
    return {
        "machine_id": machine_id,
        "time_range_hours": hours,
        "metric_filter": metric_name,
        "data": [
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "metric_name": "cycle_time_s",
                "value": 125.5,
                "unit": "s"
            },
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "metric_name": "temperature_c",
                "value": 72.3,
                "unit": "°C"
            }
        ]
    }


@router.post("/{machine_id}/trigger_anomaly")
def trigger_machine_anomaly(
    machine_id: str,
    payload: dict,  # Use dict for request body
    db: Session = Depends(get_db)
):
    """Trigger a specific anomaly for a machine"""
    anomaly_type = payload.get("anomaly_type", "unknown")
    severity = payload.get("severity", "medium")
    # Support both machine ID (int) and machine name/code (str)
    try:
        machine_id_int = int(machine_id)
        machine = db.query(models.Machine).filter(models.Machine.id == machine_id_int).first()
    except ValueError:
        # If machine_id is not an integer, treat it as machine name/code
        machine = db.query(models.Machine).filter(
            (models.Machine.name == machine_id) | (models.Machine.code == machine_id)
        ).first()

    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    # Create an incident record for the anomaly
    incident = models.Incident(
        category=f"{anomaly_type}_anomaly",
        description=f"Simulated {anomaly_type} anomaly triggered for machine {machine.name}",
        severity=severity,
        status="active",
        start_time=datetime.now(timezone.utc),
        machine_id=machine.id
    )

    db.add(incident)
    db.commit()
    db.refresh(incident)

    return {
        "message": f"Anomaly '{anomaly_type}' triggered for machine {machine.name}",
        "incident_id": incident.id,
        "machine_id": machine.id,
        "severity": severity
    }


@router.post("/{machine_id}/maintenance_event")
def create_maintenance_event(
    machine_id: str,
    payload: dict,  # Use dict for request body
    db: Session = Depends(get_db)
):
    """Create a maintenance event for a machine"""
    event_type = payload.get("event_type", "maintenance")
    operator = payload.get("operator", "system")
    description = payload.get("description")
    # Support both machine ID (int) and machine name/code (str)
    try:
        machine_id_int = int(machine_id)
        machine = db.query(models.Machine).filter(models.Machine.id == machine_id_int).first()
    except ValueError:
        # If machine_id is not an integer, treat it as machine name/code
        machine = db.query(models.Machine).filter(
            (models.Machine.name == machine_id) | (models.Machine.code == machine_id)
        ).first()

    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    event = models.Event(
        timestamp=datetime.now(timezone.utc),
        event_type=event_type,
        operator=operator,
        machine_id=machine.id,
        meta={
            "description": description or f"{event_type} event for machine {machine.name}",
            "simulated": True
        }
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    return {
        "message": f"Maintenance event '{event_type}' created for machine {machine.name}",
        "event_id": event.id,
        "machine_id": machine.id
    }


@router.get("/{machine_id}/status")
def get_machine_status(machine_id: str, db: Session = Depends(get_db)):
    """Get current status and health metrics for a machine"""
    # Support both machine ID (int) and machine name/code (str)
    try:
        machine_id_int = int(machine_id)
        machine = db.query(models.Machine).filter(models.Machine.id == machine_id_int).first()
    except ValueError:
        # If machine_id is not an integer, treat it as machine name/code
        machine = db.query(models.Machine).filter(
            (models.Machine.name == machine_id) | (models.Machine.code == machine_id)
        ).first()

    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    # Get recent incidents
    recent_incidents = db.query(models.Incident).filter(
        models.Incident.machine_id == machine.id
    ).order_by(models.Incident.created_at.desc()).limit(5).all()

    # Get recent events
    recent_events = db.query(models.Event).filter(
        models.Event.machine_id == machine.id
    ).order_by(models.Event.timestamp.desc()).limit(10).all()

    return {
        "machine": {
            "id": machine.id,
            "name": machine.name,
            "code": machine.code,
            "type": machine.type,
            "site_id": machine.site_id
        },
        "status": "operational",  # This could be calculated based on recent metrics
        "last_updated": datetime.now(timezone.utc).isoformat(),
        "recent_incidents": [
            {
                "id": incident.id,
                "category": incident.category,
                "severity": incident.severity,
                "status": incident.status,
                "created_at": incident.created_at.isoformat() if incident.created_at is not None else None
            } for incident in recent_incidents
        ],
        "recent_events": [
            {
                "id": event.id,
                "event_type": event.event_type,
                "timestamp": event.timestamp.isoformat(),
                "operator": event.operator
            } for event in recent_events
        ]
    }


@router.post("/{machine_id}/simulate_downtime")
def simulate_machine_downtime(
    machine_id: str,
    payload: dict,  # Use dict for request body
    db: Session = Depends(get_db)
):
    """Simulate downtime for a machine"""
    duration_minutes = payload.get("duration_minutes", 30)
    reason = payload.get("reason", "maintenance")
    # Support both machine ID (int) and machine name/code (str)
    try:
        machine_id_int = int(machine_id)
        machine = db.query(models.Machine).filter(models.Machine.id == machine_id_int).first()
    except ValueError:
        # If machine_id is not an integer, treat it as machine name/code
        machine = db.query(models.Machine).filter(
            (models.Machine.name == machine_id) | (models.Machine.code == machine_id)
        ).first()

    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")

    # Create downtime event
    event = models.Event(
        timestamp=datetime.now(timezone.utc),
        event_type="downtime_start",
        operator="system",
        machine_id=machine.id,
        meta={
            "reason": reason,
            "duration_minutes": duration_minutes,
            "simulated": True
        }
    )

    db.add(event)
    db.commit()
    db.refresh(event)

    return {
        "message": f"Downtime simulation started for machine {machine.name}",
        "event_id": event.id,
        "machine_id": machine.id,
        "duration_minutes": duration_minutes,
        "reason": reason
    }

