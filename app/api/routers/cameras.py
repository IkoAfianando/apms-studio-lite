from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db import models, schemas


router = APIRouter(prefix="/cameras", tags=["cameras"])


@router.get("/", response_model=list[schemas.CameraOut])
def list_cameras(db: Session = Depends(get_db)):
    return db.query(models.Camera).all()


@router.post("/", response_model=schemas.CameraOut)
def create_camera(payload: schemas.CameraCreate, db: Session = Depends(get_db)):
    c = models.Camera(**payload.dict())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

