from datetime import datetime
from typing import List, Dict, Any
import pandas as pd


def events_to_features(events: List[Dict[str, Any]]) -> pd.DataFrame:
    df = pd.DataFrame(events)
    if df.empty:
        return pd.DataFrame(columns=["hour", "event_type", "count"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df["hour"] = df["timestamp"].dt.hour
    f = df.groupby(["hour", "event_type"]).size().reset_index(name="count")
    return f

