from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON, TIMESTAMP, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.database import Base


class ProductionSite(Base):
    __tablename__ = "production_site"
    id = Column(Integer, primary_key=True)
    name = Column(Text, unique=True, nullable=False)


class Machine(Base):
    __tablename__ = "machine"
    id = Column(Integer, primary_key=True)
    code = Column(Text, unique=True)
    name = Column(Text, nullable=False)
    site_id = Column(Integer, ForeignKey("production_site.id", ondelete="SET NULL"))
    type = Column(Text)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())

    site = relationship("ProductionSite")


class Camera(Base):
    __tablename__ = "camera"
    id = Column(Integer, primary_key=True)
    camera_id = Column(Text, unique=True, nullable=False)
    site_id = Column(Integer, ForeignKey("production_site.id", ondelete="SET NULL"))
    status = Column(Text, nullable=False, default="online")
    last_seen = Column(TIMESTAMP(timezone=True))
    site = relationship("ProductionSite")


class Event(Base):
    __tablename__ = "event"
    id = Column(Integer, primary_key=True)
    timestamp = Column(TIMESTAMP(timezone=True), nullable=False)
    event_type = Column(Text, nullable=False)
    operator = Column(Text)
    serviced_by = Column(Text)
    machine_id = Column(Integer, ForeignKey("machine.id", ondelete="SET NULL"))
    meta = Column(JSON, default={})
    machine = relationship("Machine")


class Incident(Base):
    __tablename__ = "incident"
    id = Column(Integer, primary_key=True)
    machine_id = Column(Integer, ForeignKey("machine.id", ondelete="SET NULL"))
    category = Column(Text, nullable=False)
    severity = Column(Text, nullable=False)
    status = Column(Text, nullable=False)
    start_time = Column(TIMESTAMP(timezone=True), nullable=False)
    end_time = Column(TIMESTAMP(timezone=True))
    description = Column(Text)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    machine = relationship("Machine")


class Inference(Base):
    __tablename__ = "inference"
    id = Column(Integer, primary_key=True)
    machine_id = Column(Integer, ForeignKey("machine.id", ondelete="SET NULL"))
    model_name = Column(Text, nullable=False)
    model_version = Column(Text)
    severity = Column(Text)
    detection = Column(Text)
    summary = Column(Text)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    machine = relationship("Machine")


class EtlRun(Base):
    __tablename__ = "etl_run"
    id = Column(Integer, primary_key=True)
    job_name = Column(Text, nullable=False)
    status = Column(Text, nullable=False)
    started_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    finished_at = Column(TIMESTAMP(timezone=True))
    meta = Column(JSON, default={})


class ProductionMetric(Base):
    __tablename__ = "production_metric"
    id = Column(Integer, primary_key=True)
    site_id = Column(Integer, ForeignKey("production_site.id", ondelete="CASCADE"))
    period = Column(Text, nullable=False)
    metric = Column(Text, nullable=False)
    value = Column(Numeric, nullable=False)
    recorded_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    site = relationship("ProductionSite")

