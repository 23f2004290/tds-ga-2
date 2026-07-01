import time
import uuid
from collections import defaultdict

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

T = 58   # total orders in catalog
R = 17   # rate limit per 10 seconds

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Fixed catalog: orders 1..T
CATALOG = [{"id": i, "name": f"Order {i}", "price": round(i * 9.99, 2)} for i in range(1, T + 1)]

idempotency_store: dict[str, dict] = {}
rate_buckets: dict[str, list] = defaultdict(list)


def check_rate_limit(client_id: str) -> bool:
    """Returns True if allowed, False if rate-limited."""
    now = time.time()
    bucket = [t for t in rate_buckets[client_id] if now - t < 10]
    rate_buckets[client_id] = bucket
    if len(bucket) >= R:
        return False
    rate_buckets[client_id].append(now)
    return True


def rate_limited_response():
    return JSONResponse(
        status_code=429,
        headers={"Retry-After": "10"},
        content={"error": "Rate limit exceeded"},
    )


@app.post("/orders")
async def create_order(request: Request):
    client_id = request.headers.get("X-Client-Id", "_default_")
    if not check_rate_limit(client_id):
        return rate_limited_response()

    idem_key = request.headers.get("Idempotency-Key")
    if idem_key and idem_key in idempotency_store:
        return JSONResponse(status_code=201, content=idempotency_store[idem_key])

    order = {"id": str(uuid.uuid4()), "status": "created", "created_at": time.time()}
    if idem_key:
        idempotency_store[idem_key] = order

    return JSONResponse(status_code=201, content=order)


@app.get("/orders")
async def list_orders(request: Request, limit: int = 10, cursor: str = None):
    client_id = request.headers.get("X-Client-Id", "_default_")
    if not check_rate_limit(client_id):
        return rate_limited_response()

    # cursor = index into CATALOG (0-based start position for next page)
    try:
        start = int(cursor) if cursor else 0
    except (ValueError, TypeError):
        start = 0

    end = min(start + limit, T)
    items = CATALOG[start:end]
    next_cursor = str(end) if end < T else None

    return {"items": items, "next_cursor": next_cursor}
