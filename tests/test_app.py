import pytest
import json
from unittest.mock import Mock, patch
from datetime import datetime, timezone
from ingestor.app import Payload, Metric, insert_metric, on_message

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

class TestInsertMetric:
    @patch('ingestor.app.conn')
    def test_insert_numeric_metric(self, mock_conn):
        mock_cur = Mock()
        mock_conn.cursor.return_value.__enter__.return_value = mock_cur

        ts = datetime.now(timezone.utc)
        metric = Metric(name="test", value=123.0, unit="s")
        insert_metric(mock_cur, ts, "site", "edge", "source", metric)

        mock_cur.execute.assert_called_once()
        args = mock_cur.execute.call_args[0][1]
        assert args[5] == 123.0  # val_num

    @patch('ingestor.app.conn')
    def test_insert_text_metric(self, mock_conn):
        mock_cur = Mock()
        mock_conn.cursor.return_value.__enter__.return_value = mock_cur

        ts = datetime.now(timezone.utc)
        metric = Metric(name="test", value="text_value", unit=None)
        insert_metric(mock_cur, ts, "site", "edge", "source", metric)

        mock_cur.execute.assert_called_once()
        args = mock_cur.execute.call_args[0][1]
        assert args[6] == "text_value"  # val_text

class TestOnMessage:
    @patch('ingestor.app.conn')
    @patch('ingestor.app.logger')
    def test_on_message_valid(self, mock_logger, mock_conn):
        mock_cur = Mock()
        mock_conn.cursor.return_value.__enter__.return_value = mock_cur

        client = Mock()
        msg = Mock()
        msg.topic = "apms/v1/plantA/edge01/plc"
        msg.payload = json.dumps({
            "ts": "2025-09-01T12:00:00Z",
            "site_id": "plantA",
            "edge_id": "edge01",
            "source": "plc",
            "metrics": [{"name": "test", "value": 123.0}]
        }).encode('utf-8')

        on_message(client, None, msg)

        mock_cur.execute.assert_called_once()
        mock_logger.info.assert_called()

    @patch('ingestor.app.logger')
    def test_on_message_invalid_json(self, mock_logger):
        client = Mock()
        msg = Mock()
        msg.payload = b'invalid json'

        on_message(client, None, msg)

        mock_logger.error.assert_called_with("JSON decode error: Expecting value: line 1 column 1 (char 0)")
