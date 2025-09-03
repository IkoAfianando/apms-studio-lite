from typing import Dict, Any
from app.services.ai.training import SimpleModel, train_simple


MODEL_STORE: Dict[str, SimpleModel] = {}


def register_model(name: str, model: SimpleModel):
    MODEL_STORE[name] = model


def get_model(name: str) -> SimpleModel | None:
    return MODEL_STORE.get(name)


def ensure_default_models():
    if "anomaly" not in MODEL_STORE:
        m = train_simple({"Unplanned Maintenance": 1.0, "Equipment Failure": 0.2})
        register_model("anomaly", m)

