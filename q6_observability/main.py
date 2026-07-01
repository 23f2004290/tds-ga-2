import time
import uuid
from collections import deque

from fastapi import FastAPI, Request
from fastapi.responses import Response
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

EMAIL = "23f2004290@ds.study.iitm.ac.in"
START_TIME = time.time()
REQUEST_COUNTER = Counter("http_requests_total", "Total HTTP requests")
LOG_STORE: deque = deque(maxlen=1000)

app = FastAPI()


@app.middleware("http")
async def instrument(request: Request, call_next):
    REQUEST_COUNTER.inc()
    request_id = str(uuid.uuid4())
    ts = time.time()

    response = await call_next(request)

    LOG_STORE.append(
        {
            "level": "INFO",
            "ts": ts,
            "path": request.url.path,
            "request_id": request_id,
            "method": request.method,
            "status": response.status_code,
        }
    )
    return response


@app.get("/work")
async def work(n: int = 1):
    return {"email": EMAIL, "done": n}


@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/healthz")
async def healthz():
    return {"status": "ok", "uptime_s": time.time() - START_TIME}


@app.get("/logs/tail")
async def logs_tail(limit: int = 10):
    entries = list(LOG_STORE)
    return entries[-limit:]
