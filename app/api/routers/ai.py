from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db import models, schemas
from app.services.ai.model_registry import ensure_default_models
from app.services.ai.inference import recent_event_counts, simple_anomaly_scores, upsert_inferences


router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/train")
def train(db: Session = Depends(get_db)):
    # Placeholder that ensures defaults are registered
    ensure_default_models()
    return {"status": "trained"}


@router.post("/infer")
def infer(db: Session = Depends(get_db)):
    ensure_default_models()
    current = recent_event_counts(db)
    # baseline is a simple static reference here; replace with persisted model stats
    baseline = {"Unplanned Maintenance": 2.0, "Equipment Failure": 1.0, "Planned Maintenance": 3.0}
    scores = simple_anomaly_scores(current, baseline)
    upsert_inferences(db, scores)
    db.commit()
    return {"scores": scores}


@router.get("/inferences", response_model=list[schemas.InferenceOut])
def list_inferences(db: Session = Depends(get_db)):
    return db.query(models.Inference).order_by(models.Inference.created_at.desc()).limit(200).all()

