from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session

from app.db import models


def get_or_create_site(db: Session, name: Optional[str]) -> Optional[int]:
    if not name:
        return None
    site = db.query(models.ProductionSite).filter_by(name=name).first()
    if site:
        return site.id
    site = models.ProductionSite(name=name)
    db.add(site)
    db.flush()
    return site.id


def get_or_create_machine(db: Session, code: Optional[str], name: str, site_id: Optional[int]) -> models.Machine:
    if code:
        m = db.query(models.Machine).filter_by(code=code).first()
        if m:
            return m
    m = models.Machine(code=code, name=name, site_id=site_id)
    db.add(m)
    db.flush()
    return m


def ingest_log_item(
    db: Session,
    timestamp: datetime,
    event_type: str,
    operator: Optional[str],
    serviced_by: Optional[str],
    machine_code: Optional[str],
    site_name: Optional[str],
):
    site_id = get_or_create_site(db, site_name)
    machine = get_or_create_machine(db, machine_code or "UNKNOWN", machine_code or "Unknown Machine", site_id)
    ev = models.Event(
        timestamp=timestamp,
        event_type=event_type,
        operator=operator,
        serviced_by=serviced_by,
        machine_id=machine.id,
        meta={},
    )
    db.add(ev)
    return ev

