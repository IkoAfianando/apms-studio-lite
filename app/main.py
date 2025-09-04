from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from app.config import settings
from app.db.database import get_db
from app.api.routers import machines, events, incidents, dashboards, ai, etl, ingest, cameras, mongodb


app = FastAPI(title=settings.app_name)


@app.get("/health")
def health(db: Session = Depends(get_db)):
    return {"status": "ok", "env": settings.app_env}


app.include_router(machines.router)
app.include_router(events.router)
app.include_router(incidents.router)
app.include_router(dashboards.router)
app.include_router(ai.router)
app.include_router(etl.router)
app.include_router(ingest.router)
app.include_router(cameras.router)
app.include_router(mongodb.router)
