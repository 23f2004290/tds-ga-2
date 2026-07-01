from fastapi import FastAPI, Request
from fastapi.responses import Response, JSONResponse
import uuid
import time

ALLOWED_ORIGIN = "https://dash-1esd1l.example.com"
EMAIL = "23f2004290@ds.study.iitm.ac.in"

app = FastAPI()


@app.middleware("http")
async def cors_and_timing(request: Request, call_next):
    origin = request.headers.get("origin", "")

    if request.method == "OPTIONS":
        headers = {
            "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
            "Access-Control-Allow-Headers": "*",
            "Access-Control-Max-Age": "86400",
        }
        if origin == ALLOWED_ORIGIN:
            headers["Access-Control-Allow-Origin"] = ALLOWED_ORIGIN
        return Response(status_code=200, headers=headers)

    start = time.perf_counter()
    request_id = str(uuid.uuid4())

    response = await call_next(request)

    elapsed = time.perf_counter() - start
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = f"{elapsed:.6f}"

    if origin == ALLOWED_ORIGIN:
        response.headers["Access-Control-Allow-Origin"] = ALLOWED_ORIGIN

    return response


@app.get("/stats")
async def stats(values: str):
    nums = list(map(int, values.split(",")))
    n = len(nums)
    s = sum(nums)
    return {
        "email": EMAIL,
        "count": n,
        "sum": s,
        "min": min(nums),
        "max": max(nums),
        "mean": s / n,
    }
