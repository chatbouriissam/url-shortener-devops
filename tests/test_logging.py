import json
import logging

from fastapi.testclient import TestClient

from app.main import app
from app.observability import JsonFormatter

client = TestClient(app)


def log_entries(caplog):
    return [json.loads(JsonFormatter().format(r)) for r in caplog.records if r.name == "app"]


def test_request_is_logged_as_json(caplog):
    caplog.set_level(logging.INFO, logger="app")
    client.post("/shorten", json={"url": "https://example.com"})
    entry = log_entries(caplog)[-1]
    assert entry["level"] == "INFO"
    assert entry["method"] == "POST" and entry["path"] == "/shorten" and entry["status"] == 201
    assert entry["duration_ms"] >= 0 and "timestamp" in entry


def test_errors_are_logged_at_warning(caplog):
    caplog.set_level(logging.INFO, logger="app")
    client.get("/does-not-exist")
    entry = log_entries(caplog)[-1]
    assert entry["level"] == "WARNING" and entry["status"] == 404
    assert entry["path"] == "/{code}" and entry["url"] == "/does-not-exist"


def test_health_and_metrics_are_not_logged(caplog):
    caplog.set_level(logging.INFO, logger="app")
    client.get("/health")
    client.get("/metrics")
    assert log_entries(caplog) == []