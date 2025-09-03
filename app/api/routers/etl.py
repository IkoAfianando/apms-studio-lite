from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.services import etl as etl_service
from app.db import models, schemas


router = APIRouter(prefix="/etl", tags=["etl"])


@router.post("/run")
def run_etl(db: Session = Depends(get_db)):
    run = etl_service.start_etl(db, job_name="daily_etl")
    meta1 = etl_service.etl_events_to_incidents(db)
    meta2 = etl_service.aggregate_production_metrics(db)
    etl_service.finish_etl(db, run, status="succeeded", meta={**meta1, **meta2})
    db.commit()
    return {"run_id": run.id, "meta": run.meta}


@router.get("/runs", response_model=list[schemas.EtlRunOut])
def list_runs(db: Session = Depends(get_db)):
    return db.query(models.EtlRun).order_by(models.EtlRun.started_at.desc()).limit(50).all()

