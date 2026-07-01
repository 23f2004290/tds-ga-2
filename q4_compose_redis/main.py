import os
from fastapi import FastAPI
from fastapi.responses import JSONResponse
import redis

app = FastAPI()
r = redis.Redis.from_url(os.environ.get("REDIS_URL", "redis://redis:6379"), decode_responses=True)


@app.post("/hit/{key}")
async def hit(key: str):
    count = r.incr(key)
    return {"key": key, "count": count}


@app.get("/count/{key}")
async def count(key: str):
    val = r.get(key)
    return {"key": key, "count": int(val) if val is not None else 0}


@app.get("/healthz")
async def healthz():
    try:
        r.ping()
        return {"status": "ok", "redis": "up"}
    except Exception:
        return JSONResponse(status_code=500, content={"status": "error", "redis": "down"})
