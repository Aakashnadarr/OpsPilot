
from fastapi import FastAPI, Request, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import time

from app.routes.users import router as users_router

app = FastAPI(title="OpsPilot Demo Application")

# Count incoming HTTP requests
REQUEST_COUNT = Counter(
    "opspilot_http_requests_total",
    "Total number of HTTP requests",
    ["method", "endpoint", "status"]
)

# Measure HTTP request duration
REQUEST_LATENCY = Histogram(
    "opspilot_http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "endpoint"]
)


@app.middleware("http")
async def monitor_requests(request: Request, call_next):
    if request.url.path == "/metrics":
        return await call_next(request)

    start_time = time.time()

    response = await call_next(request)

    duration = time.time() - start_time

    REQUEST_COUNT.labels(
        request.method,
        request.url.path,
        str(response.status_code)
    ).inc()

    REQUEST_LATENCY.labels(
        request.method,
        request.url.path
    ).observe(duration)

    return response


@app.get("/")
def home():
    return {"message": "Welcome to OpsPilot Demo Application"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/metrics")
def metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


app.include_router(users_router)
