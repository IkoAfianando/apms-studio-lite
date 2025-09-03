from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db import models, schemas


router = APIRouter(prefix="/events", tags=["events"])


@router.get("/", response_model=list[schemas.EventOut])
def list_events(db: Session = Depends(get_db)):
    return db.query(models.Event).order_by(models.Event.timestamp.desc()).limit(200).all()


@router.post("/", response_model=schemas.EventOut)
def create_event(payload: schemas.EventCreate, db: Session = Depends(get_db)):
    ev = models.Event(**payload.dict())
    db.add(ev)
    db.commit()
    db.refresh(ev)
    return ev

