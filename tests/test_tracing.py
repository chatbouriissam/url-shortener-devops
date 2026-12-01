import json
import logging

from fastapi.testclient import TestClient
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app.main import app
from app.observability import JsonFormatter

exporter = InMemorySpanExporter()
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(exporter))
trace.set_tracer_provider(provider)  # FastAPI starts tracing as soon as a provider exists
client = TestClient(app)


def server_spans():
    return [s for s in exporter.get_finished_spans() if s.parent is None or s.parent.is_remote]


def test_request_creates_a_span_named_after_the_route():
    exporter.clear()
    client.get("/does-not-exist")
    span = server_spans()[-1]
    assert span.name == "GET /{code}"
    assert span.attributes["http.response.status_code"] == 404


def test_trace_id_in_log_matches_the_span(caplog):
    exporter.clear()
    caplog.set_level(logging.INFO, logger="app")
    client.post("/shorten", json={"url": "https://example.com"})
    record = next(r for r in caplog.records if r.name == "app")
    entry = json.loads(JsonFormatter().format(record))
    assert entry["trace_id"] == format(server_spans()[-1].context.trace_id, "032x")


def test_incoming_traceparent_is_continued():
    exporter.clear()
    trace_id = "0af7651916cd43dd8448eb211c80319c"
    client.get("/does-not-exist", headers={"traceparent": f"00-{trace_id}-b7ad6b7169203331-01"})
    assert format(server_spans()[-1].context.trace_id, "032x") == trace_id


def test_health_and_metrics_are_not_traced():
    exporter.clear()
    client.get("/health")
    client.get("/metrics")
    assert exporter.get_finished_spans() == ()