from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db import schemas
from app.services.ingestor import ingest_log_item


router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/logs")
def ingest_logs(payload: schemas.IngestLogsRequest, db: Session = Depends(get_db)):
    count = 0
    for item in payload.items:
        ingest_log_item(
            db=db,
            timestamp=item.timestamp,
            event_type=item.event_type,
            operator=item.operator,
            serviced_by=item.serviced_by,
            machine_code=item.machine_code,
            site_name=payload.site,
        )
        count += 1
    db.commit()
    return {"ingested": count}

