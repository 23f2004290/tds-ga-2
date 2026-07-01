import time
import uuid
from collections import defaultdict

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

ALLOWED_ORIGIN = "https://app-t4u12g.example.com"
EXAM_ORIGIN = "https://exam.sanand.workers.dev"
EMAIL = "23f2004290@ds.study.iitm.ac.in"
B = 15   # rate-limit bucket per 10s

app = FastAPI()
rate_buckets: dict = defaultdict(list)


@app.middleware("http")
async def middleware_stack(request: Request, call_next):
    origin = request.headers.get("origin", "")
    client_id = request.headers.get("X-Client-Id", "")

    # Preflight
    if request.method == "OPTIONS":
        headers = {
            "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
            "Access-Control-Allow-Headers": "*",
            "Access-Control-Max-Age": "86400",
        }
        if origin in (ALLOWED_ORIGIN, EXAM_ORIGIN):
            headers["Access-Control-Allow-Origin"] = origin
        return Response(status_code=200, headers=headers)

    # Rate limiting
    if client_id:
        now = time.time()
        bucket = [t for t in rate_buckets[client_id] if now - t < 10]
        rate_buckets[client_id] = bucket
        if len(bucket) >= B:
            return JSONResponse(
                status_code=429,
                headers={"Retry-After": "10"},
                content={"error": "Rate limit exceeded"},
            )
        rate_buckets[client_id].append(now)

    # Request context — store request_id for the route handler to read
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.request_id = request_id

    response = await call_next(request)

    # Set header in middleware too (belt-and-suspenders)
    response.headers["X-Request-ID"] = request_id
    if origin in (ALLOWED_ORIGIN, EXAM_ORIGIN):
        response.headers["Access-Control-Allow-Origin"] = origin

    return response


@app.get("/ping")
async def ping(request: Request, response: Response):
    # FastAPI Response injection is the most reliable way to set response headers
    request_id = getattr(request.state, "request_id", str(uuid.uuid4()))
    response.headers["X-Request-ID"] = request_id
    return {"email": EMAIL, "request_id": request_id}
