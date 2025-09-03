from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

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

