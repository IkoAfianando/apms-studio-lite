from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db import models, schemas


router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.get("/", response_model=list[schemas.IncidentOut])
def list_incidents(db: Session = Depends(get_db)):
    return db.query(models.Incident).order_by(models.Incident.start_time.desc()).limit(200).all()


@router.post("/", response_model=schemas.IncidentOut)
def create_incident(payload: schemas.IncidentCreate, db: Session = Depends(get_db)):
    inc = models.Incident(**payload.dict())
    db.add(inc)
    db.commit()
    db.refresh(inc)
    return inc


@router.patch("/{incident_id}", response_model=schemas.IncidentOut)
def update_incident(incident_id: int, payload: schemas.IncidentUpdate, db: Session = Depends(get_db)):
    inc = db.query(models.Incident).get(incident_id)
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
    for k, v in payload.dict(exclude_unset=True).items():
        setattr(inc, k, v)
    db.add(inc)
    db.commit()
    db.refresh(inc)
    return inc

