from datetime import timedelta
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db import models
from app.utils.time import now_utc


def recent_event_counts(db: Session) -> Dict[str, float]:
    since = now_utc() - timedelta(days=1)
    rows = (
        db.query(models.Event.event_type, func.count(models.Event.id))
        .filter(models.Event.timestamp >= since)
        .group_by(models.Event.event_type)
        .all()
    )
    return {et: float(cnt) for et, cnt in rows}


def simple_anomaly_scores(current: Dict[str, float], baseline: Dict[str, float]) -> Dict[str, float]:
    # difference from baseline as anomaly score
    keys = set(current) | set(baseline)
    return {k: abs(current.get(k, 0.0) - baseline.get(k, 0.0)) for k in keys}


def upsert_inferences(db: Session, scores: Dict[str, float]):
    # map event_type anomalies to human-readable detections
    mapping = {
        "Unplanned Maintenance": ("Anomaly", "High", "Spike in unplanned maintenance"),
        "Equipment Failure": ("Anomaly", "Critical", "Increased equipment failures"),
        "Planned Maintenance": ("Info", "Low", "Planned maintenance level change"),
        "Cooldown": ("Info", "Low", "Cooldown activity change"),
        "Setup": ("Info", "Low", "Setup activity change"),
    }
    for k, score in scores.items():
        if k not in mapping:
            continue
        model_name, severity, summary = mapping[k]
        inf = models.Inference(
            machine_id=None,
            model_name=model_name,
            model_version="v0.1",
            severity=severity,
            detection=f"{k} anomaly score: {score:.2f}",
            summary=summary,
        )
        db.add(inf)

