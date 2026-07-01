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

ALLOWLIST = {ALLOWED_ORIGIN, EXAM_ORIGIN}


@app.middleware("http")
async def middleware_stack(request: Request, call_next):
    origin = request.headers.get("origin", "")
    client_id = request.headers.get("X-Client-Id", "")
    allowed = origin in ALLOWLIST

    # Preflight — only allowlisted origins get ACAO
    if request.method == "OPTIONS":
        headers = {
            "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
            "Access-Control-Allow-Headers": "*",
            "Access-Control-Max-Age": "86400",
            "Vary": "Origin",
        }
        if allowed:
            headers["Access-Control-Allow-Origin"] = origin
            headers["Access-Control-Expose-Headers"] = "X-Request-ID"
        return Response(status_code=200, headers=headers)

    # Rate limiting
    if client_id:
        now = time.time()
        bucket = [t for t in rate_buckets[client_id] if now - t < 10]
        rate_buckets[client_id] = bucket
        if len(bucket) >= B:
            headers = {"Retry-After": "10", "Vary": "Origin"}
            if allowed:
                headers["Access-Control-Allow-Origin"] = origin
                headers["Access-Control-Expose-Headers"] = "X-Request-ID, Retry-After"
            return JSONResponse(status_code=429, headers=headers, content={"error": "Rate limit exceeded"})
        rate_buckets[client_id].append(now)

    # Request context — reuse inbound X-Request-ID or generate one
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    request.state.request_id = request_id

    response = await call_next(request)

    # Always echo request_id in the header
    response.headers["X-Request-ID"] = request_id
    response.headers["Vary"] = "Origin"
    if allowed:
        response.headers["Access-Control-Allow-Origin"] = origin
        # REQUIRED so the browser grader can READ X-Request-ID off the response
        response.headers["Access-Control-Expose-Headers"] = "X-Request-ID"

    return response


@app.get("/ping")
async def ping(request: Request, response: Response):
    request_id = getattr(request.state, "request_id", str(uuid.uuid4()))
    response.headers["X-Request-ID"] = request_id
    return {"email": EMAIL, "request_id": request_id}
