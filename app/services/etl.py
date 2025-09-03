from datetime import timedelta
from typing import Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db import models
from app.utils.time import now_utc


def start_etl(db: Session, job_name: str) -> models.EtlRun:
    run = models.EtlRun(job_name=job_name, status="running", started_at=now_utc(), meta={})
    db.add(run)
    db.flush()
    return run


def finish_etl(db: Session, run: models.EtlRun, status: str = "succeeded", meta: Dict[str, Any] | None = None):
    run.status = status
    run.finished_at = now_utc()
    if meta:
        run.meta = meta
    db.add(run)


def etl_events_to_incidents(db: Session) -> Dict[str, Any]:
    """Simple ETL: convert recent events into incidents skeletons by rules."""
    rules = {
        "Scheduled Maintenance": ("Planned Maintenance", "Low"),
        "Unplanned Maintenance": ("Unplanned Maintenance", "High"),
        "Equipment Failure": ("Equipment Failure", "Critical"),
        "Setup": ("Planned Maintenance", "Low"),
        "Cooldown": ("Other", "Low"),
    }
    since = now_utc() - timedelta(days=2)
    events = (
        db.query(models.Event)
        .filter(models.Event.timestamp >= since)
        .all()
    )
    created = 0
    for ev in events:
        if ev.event_type in rules:
            category, severity = rules[ev.event_type]
            exists = (
                db.query(models.Incident)
                .filter(
                    models.Incident.machine_id == ev.machine_id,
                    models.Incident.category == category,
                    models.Incident.start_time == ev.timestamp,
                )
                .first()
            )
            if exists:
                continue
            inc = models.Incident(
                machine_id=ev.machine_id,
                category=category,
                severity=severity,
                status="In Progress",
                start_time=ev.timestamp,
                description=f"Auto-created from event {ev.id}",
            )
            db.add(inc)
            created += 1
    return {"created_incidents": created, "processed_events": len(events)}


def aggregate_production_metrics(db: Session) -> Dict[str, Any]:
    """Aggregate sample production metrics into production_metric table."""
    # Demo aggregation: count incidents by site as a proxy metric
    rows = (
        db.query(
            models.ProductionSite.id.label("site_id"),
            func.count(models.Incident.id).label("cnt"),
        )
        .join(models.Machine, models.Machine.site_id == models.ProductionSite.id, isouter=True)
        .join(models.Incident, models.Incident.machine_id == models.Machine.id, isouter=True)
        .group_by(models.ProductionSite.id)
        .all()
    )
    inserted = 0
    for r in rows:
        pm = models.ProductionMetric(
            site_id=r.site_id,
            period="daily",
            metric="incidents_count",
            value=float(r.cnt or 0),
        )
        db.add(pm)
        inserted += 1
    return {"inserted_metrics": inserted}

