import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'ingestor'))

import pytest
import json
from unittest.mock import Mock
from datetime import datetime, timezone
from app import Payload, Metric

class TestPayloadValidation:
    def test_valid_payload(self):
        data = {
            "ts": "2025-09-01T12:00:00Z",
            "site_id": "plantA",
            "edge_id": "edge01",
            "source": "plc",
            "metrics": [
                {"name": "cycle_time_s", "value": 123.0, "unit": "s"}
            ]
        }
        payload = Payload(**data)
        assert payload.site_id == "plantA"
        assert len(payload.metrics) == 1

    def test_invalid_payload_missing_ts(self):
        data = {
            "site_id": "plantA",
            "edge_id": "edge01",
            "metrics": []
        }
        with pytest.raises(Exception):
            Payload(**data)

    def test_metric_model(self):
        metric = Metric(name="test", value=123.0, unit="s")
        assert metric.name == "test"
        assert metric.value == 123.0
        assert metric.unit == "s"

    def test_metric_with_text_value(self):
        metric = Metric(name="status", value="running", unit=None)
        assert metric.name == "status"
        assert metric.value == "running"
        assert metric.unit is None
