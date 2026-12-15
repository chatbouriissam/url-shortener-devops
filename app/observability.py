import json
import logging
import sys
import time
from datetime import UTC, datetime

from fastapi import FastAPI, Request, Response
from opentelemetry import trace
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

REQUESTS = Counter("http_requests_total", "Total HTTP requests", ["method", "path", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Request latency in seconds", ["method", "path"])
QUIET_PATHS = {"/metrics", "/health"}  # scrapes and probes would flood logs and traces
# FastAPI's built-in OpenTelemetry: we only keep traces (metrics are Prometheus, logs are ours).
TELEMETRY = {"metrics": False, "logs": False, "exclude": lambda scope: scope["path"] in QUIET_PATHS}
logger = logging.getLogger("app")


class JsonFormatter(logging.Formatter):
    """One JSON object per line: easy to search, filter and ship to a log platform."""

    def format(self, record: logging.LogRecord) -> str:
        created = datetime.fromtimestamp(record.created, UTC)
        entry = {
            "timestamp": created.isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "message": record.getMessage(),
            **getattr(record, "fields", {}),
        }
        return json.dumps(entry)


def setup_logging() -> None:
    if not logger.handlers:  # no duplicate handlers on reload or repeated imports
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)


def setup_observability(app: FastAPI) -> None:
    setup_logging()

    @app.middleware("http")
    async def track(request: Request, call_next):
        start = time.perf_counter()
        status, error = 500, None
        try:
            response = await call_next(request)
            status = response.status_code
            response.headers.setdefault("X-Content-Type-Options", "nosniff")
            response.headers.setdefault("X-Frame-Options", "DENY")
            response.headers.setdefault("Referrer-Policy", "no-referrer")
            response.headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
            return response
        except Exception as exc:
            error = type(exc).__name__
            raise
        finally:
            duration = time.perf_counter() - start
            route = request.scope.get("route")
            path = route.path if route else "unmatched"  # template, not raw URL: keeps labels few
            REQUESTS.labels(request.method, path, status).inc()
            LATENCY.labels(request.method, path).observe(duration)
            if path not in QUIET_PATHS:
                level = logging.ERROR if status >= 500 else logging.WARNING if status >= 400 else logging.INFO
                fields = {"method": request.method, "path": path, "url": request.url.path,
                          "status": status, "duration_ms": round(duration * 1000, 2)}
                ctx = trace.get_current_span().get_span_context()  # span opened by FastAPI
                if ctx.is_valid:
                    fields["trace_id"] = format(ctx.trace_id, "032x")  # links a log line to its trace
                if error:
                    fields["error"] = error
                logger.log(level, "request completed", extra={"fields": fields})

    @app.get("/metrics", include_in_schema=False)
    def metrics():
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)