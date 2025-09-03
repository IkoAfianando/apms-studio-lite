from datetime import timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.db.database import get_db
from app.db import models
from app.utils.time import now_utc


router = APIRouter(prefix="/dashboards", tags=["dashboards"])


@router.get("/overview")
def overview(db: Session = Depends(get_db)):
    # Cameras status summary
    total_cameras = db.query(func.count(models.Camera.id)).scalar() or 0
    online = db.query(func.count(models.Camera.id)).filter(models.Camera.status == "online").scalar() or 0
    maintenance = db.query(func.count(models.Camera.id)).filter(models.Camera.status == "maintenance").scalar() or 0
    offline = total_cameras - online - maintenance

    # Inference counts by severity last 24h
    since = now_utc() - timedelta(hours=24)
    inf_rows = (
        db.query(models.Inference.severity, func.count(models.Inference.id))
        .filter(models.Inference.created_at >= since)
        .group_by(models.Inference.severity)
        .all()
    )
    inference_summary = {k or "Unknown": int(v) for k, v in inf_rows}

    # Recent incidents (today)
    today = now_utc().date()
    incid = (
        db.query(models.Incident)
        .filter(func.date(models.Incident.start_time) == today)
        .order_by(models.Incident.start_time.desc())
        .limit(10)
        .all()
    )
    return {
        "cameras": {
            "total": total_cameras,
            "online": online,
            "maintenance": maintenance,
            "offline": offline,
        },
        "inferences_last_24h": inference_summary,
        "recent_incidents": [
            {
                "id": i.id,
                "machine_id": i.machine_id,
                "category": i.category,
                "status": i.status,
                "start_time": i.start_time,
            }
            for i in incid
        ],
    }


@router.get("/downtime-trends")
def downtime_trends(db: Session = Depends(get_db)):
    # Simple aggregation: counts per category this month
    cur_month = func.date_trunc("month", func.now())
    rows = (
        db.query(models.Incident.category, func.count(models.Incident.id))
        .filter(func.date_trunc("month", models.Incident.start_time) == cur_month)
        .group_by(models.Incident.category)
        .all()
    )
    return {"by_category": {k: int(v) for k, v in rows}}


@router.get("/root-cause")
def root_cause(db: Session = Depends(get_db)):
    rows = (
        db.query(models.Incident)
        .order_by(models.Incident.start_time.desc())
        .limit(50)
        .all()
    )
    return [
        {
            "id": r.id,
            "machine_id": r.machine_id,
            "category": r.category,
            "severity": r.severity,
            "status": r.status,
            "start_time": r.start_time,
            "end_time": r.end_time,
        }
        for r in rows
    ]

