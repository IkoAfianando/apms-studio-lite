from datetime import datetime
from typing import Optional, Any, List
from pydantic import BaseModel


class ProductionSiteBase(BaseModel):
    name: str


class ProductionSiteOut(ProductionSiteBase):
    id: int
    class Config:
        orm_mode = True


class MachineBase(BaseModel):
    name: str
    code: Optional[str] = None
    site_id: Optional[int] = None
    type: Optional[str] = None


class MachineCreate(MachineBase):
    pass


class MachineOut(MachineBase):
    id: int
    class Config:
        orm_mode = True


class CameraBase(BaseModel):
    camera_id: str
    site_id: Optional[int] = None
    status: Optional[str] = "online"
    last_seen: Optional[datetime] = None


class CameraCreate(CameraBase):
    pass


class CameraOut(CameraBase):
    id: int
    class Config:
        orm_mode = True


class EventBase(BaseModel):
    timestamp: datetime
    event_type: str
    operator: Optional[str] = None
    serviced_by: Optional[str] = None
    machine_id: Optional[int] = None
    meta: Optional[Any] = None


class EventCreate(EventBase):
    pass


class EventOut(EventBase):
    id: int
    class Config:
        orm_mode = True


class IncidentBase(BaseModel):
    machine_id: Optional[int] = None
    category: str
    severity: str
    status: str
    start_time: datetime
    end_time: Optional[datetime] = None
    description: Optional[str] = None


class IncidentCreate(IncidentBase):
    pass


class IncidentUpdate(BaseModel):
    status: Optional[str] = None
    end_time: Optional[datetime] = None
    description: Optional[str] = None


class IncidentOut(IncidentBase):
    id: int
    class Config:
        orm_mode = True


class InferenceBase(BaseModel):
    machine_id: Optional[int] = None
    model_name: str
    model_version: Optional[str] = None
    severity: Optional[str] = None
    detection: Optional[str] = None
    summary: Optional[str] = None


class InferenceCreate(InferenceBase):
    pass


class InferenceOut(InferenceBase):
    id: int
    created_at: datetime
    class Config:
        orm_mode = True


class EtlRunOut(BaseModel):
    id: int
    job_name: str
    status: str
    started_at: datetime
    finished_at: Optional[datetime]
    meta: Optional[Any]
    class Config:
        orm_mode = True


class ProductionMetricBase(BaseModel):
    site_id: int
    period: str
    metric: str
    value: float
    recorded_at: Optional[datetime] = None


class ProductionMetricCreate(ProductionMetricBase):
    pass


class ProductionMetricOut(ProductionMetricBase):
    id: int
    class Config:
        orm_mode = True


class IngestLogItem(BaseModel):
    timestamp: datetime
    event_type: str
    operator: Optional[str]
    serviced_by: Optional[str]
    machine_code: Optional[str]


class IngestLogsRequest(BaseModel):
    site: Optional[str] = None
    items: List[IngestLogItem]

